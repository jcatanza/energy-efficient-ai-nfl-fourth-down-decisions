# Every model reply of the study, by run

Written by `all_replies/build_all_replies.py`. `results/all_replies.csv` holds one row per call of systems B to F, `results/all_replies_g_heuristics.csv` one row per call of system G and the heuristics trials, and `results/all_replies_g_no_labels.csv` one row per call of G without its two risk labels; `all_replies/README.md` says what each column holds.
A valid reply is one whose outcome is `ok`.

## Systems B to F: results/all_replies.csv

| Plays | Run | Run file | Models | Plays asked | Rows (calls) | Valid replies |
|---|---|---|---|---|---|---|
| 50 study plays | Reason before choice | `trial_reason_first.jsonl` | 7 | 50 | 3,150 | 2,998 |
| 50 study plays | Large models, pilot | `trial_large_pilot.jsonl` | 2 | 5 | 20 | 20 |
| 200 test plays | Small models | `trial_200.jsonl` | 6 | 200 | 10,800 | 10,458 |
| 200 test plays | Qwen 2.5 7B on OpenRouter, replaced by the Colab run | `trial_200.jsonl` | 1 | 200 | 1,800 | 1,259 |
| 200 test plays | Qwen 2.5 7B on Colab | `trial_200_qwen_colab.jsonl` | 1 | 200 | 1,800 | 1,800 |
| 200 test plays | Reasoning models, pilot | `trial_reasoning_pilot.jsonl` | 6 | 5 | 60 | 60 |
| 200 test plays | Reasoning models | `trial_reasoning_200_qwen.jsonl` | 1 | 200 | 1,800 | 1,799 |
| 200 test plays | Reasoning models | `trial_reasoning_200_rest.jsonl` | 5 | 200 | 9,000 | 8,957 |
| 200 test plays | Large models | `trial_large_200.jsonl` | 2 | 200 | 2,400 | 2,400 |
| 200 test plays | System D, actions in reverse order | `trial_200_position.jsonl` | 6 | 200 | 3,600 | 3,506 |
| 200 test plays | Systems B and C, actions in reverse order | `trial_200_position_bc.jsonl` | 6 | 200 | 7,200 | 6,960 |
| 200 test plays | Systems B and C, actions in reverse order | `trial_200_position_bc_gemma4.jsonl` | 1 | 200 | 1,200 | 1,200 |
| 200 test plays | Systems B and C, actions in rotation 2 | `trial_200_rotation2_bc.jsonl` | 6 | 102 | 3,672 | 3,657 |
| 200 test plays | Systems B and C, actions in rotation 3 | `trial_200_rotation3_bc.jsonl` | 6 | 102 | 3,672 | 3,451 |
| 200 test plays | Systems B and C, usual order, asked again on 11 November | `trial_200_usual_rerun_bc.jsonl` | 6 | 200 | 7,200 | 6,897 |
| 200 test plays | Gemma 4 26B A4B on Colab, 4-bit, pilot | `colab_gemma4/trial_200_gemma4_colab_awq-4bit_pilot.jsonl` | 1 | 10 | 30 | 30 |
| 200 test plays | Gemma 4 26B A4B on Colab, 4-bit | `colab_gemma4/trial_200_gemma4_colab_awq-4bit_full.jsonl` | 1 | 200 | 1,800 | 1,800 |
| 100 between plays | Usual order | `trial_between_usual.jsonl` | 3 | 100 | 2,700 | 2,686 |
| 100 between plays | Usual order | `trial_between_usual_gemma4.jsonl` | 1 | 100 | 900 | 900 |
| 100 between plays | Actions in reverse order | `trial_between_reordered.jsonl` | 3 | 50 | 1,350 | 1,343 |
| 100 between plays | Actions in reverse order | `trial_between_reordered_gemma4.jsonl` | 1 | 50 | 450 | 450 |
| 100 between plays | Actions in rotation 2 | `trial_between_rotation2.jsonl` | 3 | 50 | 1,350 | 1,331 |
| 100 between plays | Actions in rotation 2 | `trial_between_rotation2_gemma4.jsonl` | 1 | 50 | 450 | 450 |
| 100 between plays | Actions in rotation 3 | `trial_between_rotation3.jsonl` | 3 | 50 | 1,350 | 1,344 |
| 100 between plays | Actions in rotation 3 | `trial_between_rotation3_gemma4.jsonl` | 1 | 50 | 450 | 450 |
| 100 between plays | Usual order | `trial_between_usual_large.jsonl` | 2 | 100 | 1,200 | 1,200 |
| 100 between plays | Usual order | `trial_between_usual_reasoning_rest.jsonl` | 4 | 100 | 3,600 | 3,576 |
| 100 between plays | Usual order | `trial_between_usual_reasoning_qwen.jsonl` | 1 | 100 | 900 | 845 |
| 100 between plays | Usual order, Qwen 2.5 7B on Colab | `trial_between_usual_qwen_colab.jsonl` | 1 | 100 | 900 | 900 |
| 100 between plays | Actions in reverse order | `trial_between_reordered_more_models.jsonl` | 4 | 50 | 1,800 | 1,783 |
| 100 between plays | Actions in rotation 2 | `trial_between_rotation2_more_models.jsonl` | 4 | 50 | 1,800 | 1,788 |
| 100 between plays | Actions in rotation 3 | `trial_between_rotation3_more_models.jsonl` | 4 | 50 | 1,800 | 1,793 |
| 100 between plays | Actions in reverse order, Qwen 2.5 7B on Colab | `trial_between_reordered_qwen_colab.jsonl` | 1 | 50 | 450 | 450 |
| 100 between plays | Actions in rotation 2, Qwen 2.5 7B on Colab | `trial_between_rotation2_qwen_colab.jsonl` | 1 | 50 | 450 | 450 |
| 100 between plays | Actions in rotation 3, Qwen 2.5 7B on Colab | `trial_between_rotation3_qwen_colab.jsonl` | 1 | 50 | 450 | 449 |
| 200 test plays | Actions in reverse order | `trial_200_reversed_more_models.jsonl` | 5 | 98 | 3,822 | 3,800 |
| 200 test plays | Actions in rotation 2 | `trial_200_rotation2_more_models.jsonl` | 8 | 102 | 5,508 | 5,480 |
| 200 test plays | Actions in rotation 3 | `trial_200_rotation3_more_models.jsonl` | 8 | 102 | 5,508 | 5,497 |
| 200 test plays | Actions in reverse order, Qwen 2.5 7B on Colab | `trial_200_reversed_qwen_colab.jsonl` | 1 | 98 | 882 | 882 |
| 200 test plays | Actions in rotation 2, Qwen 2.5 7B on Colab | `trial_200_rotation2_qwen_colab.jsonl` | 1 | 102 | 918 | 917 |
| 200 test plays | Actions in rotation 3, Qwen 2.5 7B on Colab | `trial_200_rotation3_qwen_colab.jsonl` | 1 | 102 | 918 | 918 |
| 100 between plays | Actions in reverse order, Qwen3.5-9B with reasoning on | `trial_between_reordered_reasoning_qwen.jsonl` | 1 | 50 | 450 | 428 |
| 100 between plays | Actions in rotation 2, Qwen3.5-9B with reasoning on | `trial_between_rotation2_reasoning_qwen.jsonl` | 1 | 50 | 450 | 431 |
| 100 between plays | Actions in rotation 3, Qwen3.5-9B with reasoning on | `trial_between_rotation3_reasoning_qwen.jsonl` | 1 | 50 | 450 | 435 |
| 200 test plays | Actions in reverse order, Qwen3.5-9B with reasoning on | `trial_200_reversed_reasoning_qwen.jsonl` | 1 | 98 | 882 | 831 |
| 200 test plays | Actions in rotation 2, Qwen3.5-9B with reasoning on | `trial_200_rotation2_reasoning_qwen.jsonl` | 1 | 102 | 918 | 871 |
| 200 test plays | Actions in rotation 3, Qwen3.5-9B with reasoning on | `trial_200_rotation3_reasoning_qwen.jsonl` | 1 | 102 | 918 | 878 |
| 200 test plays | Nimble and its base model on Colab, pilot | `colab_nimble/pilot/nimble_200_usual.jsonl` | 2 | 5 | 30 | 30 |
| 200 test plays | Nimble and its base model on Colab, usual order | `colab_nimble/full/nimble_200_usual.jsonl` | 2 | 200 | 1,200 | 1,200 |
| 200 test plays | Nimble and its base model on Colab, actions in reverse order | `colab_nimble/full/nimble_200_reversed.jsonl` | 2 | 98 | 588 | 588 |
| 200 test plays | Nimble and its base model on Colab, actions in rotation 2 | `colab_nimble/full/nimble_200_rotation2.jsonl` | 2 | 102 | 612 | 612 |
| 200 test plays | Nimble and its base model on Colab, actions in rotation 3 | `colab_nimble/full/nimble_200_rotation3.jsonl` | 2 | 102 | 612 | 612 |
| 100 between plays | Nimble and its base model on Colab, usual order | `colab_nimble/full/nimble_between_usual.jsonl` | 2 | 100 | 600 | 600 |
| 100 between plays | Nimble and its base model on Colab, actions in reverse order | `colab_nimble/full/nimble_between_reversed.jsonl` | 2 | 50 | 300 | 300 |
| 100 between plays | Nimble and its base model on Colab, actions in rotation 2 | `colab_nimble/full/nimble_between_rotation2.jsonl` | 2 | 50 | 300 | 300 |
| 100 between plays | Nimble and its base model on Colab, actions in rotation 3 | `colab_nimble/full/nimble_between_rotation3.jsonl` | 2 | 50 | 300 | 300 |
| 200 test plays | Tev1 and its base models on Colab, pilot | `colab_tev1/pilot/tev1_200_usual.jsonl` | 4 | 5 | 60 | 60 |
| 200 test plays | Tev1 and its base models on Colab, usual order | `colab_tev1/full/tev1_200_usual.jsonl` | 4 | 200 | 2,400 | 2,400 |
| 200 test plays | Tev1 and its base models on Colab, actions in reverse order | `colab_tev1/full/tev1_200_reversed.jsonl` | 4 | 98 | 1,176 | 1,176 |
| 200 test plays | Tev1 and its base models on Colab, actions in rotation 2 | `colab_tev1/full/tev1_200_rotation2.jsonl` | 4 | 102 | 1,224 | 1,224 |
| 200 test plays | Tev1 and its base models on Colab, actions in rotation 3 | `colab_tev1/full/tev1_200_rotation3.jsonl` | 4 | 102 | 1,224 | 1,224 |
| 100 between plays | Tev1 and its base models on Colab, usual order | `colab_tev1/full/tev1_between_usual.jsonl` | 4 | 100 | 1,200 | 1,200 |
| 100 between plays | Tev1 and its base models on Colab, actions in reverse order | `colab_tev1/full/tev1_between_reversed.jsonl` | 4 | 50 | 600 | 600 |
| 100 between plays | Tev1 and its base models on Colab, actions in rotation 2 | `colab_tev1/full/tev1_between_rotation2.jsonl` | 4 | 50 | 600 | 600 |
| 100 between plays | Tev1 and its base models on Colab, actions in rotation 3 | `colab_tev1/full/tev1_between_rotation3.jsonl` | 4 | 50 | 600 | 600 |

In all: 116,804 rows from 64 run files, 114,434 of them valid replies, from 21 model names.

Outcomes: `bad_action` 1,062, `call_error` 542, `empty` 254, `missing_field` 11, `not_json` 501, `ok` 114,434.

A repeated call leaves its earlier failed attempt in the run file. These earlier records are not rows: 519 in all, in `trial_reasoning_200_rest.jsonl` (162), `trial_large_200.jsonl` (1), `trial_200_position.jsonl` (11), `trial_200_position_bc.jsonl` (136), `trial_200_rotation2_bc.jsonl` (48), `trial_200_rotation3_bc.jsonl` (144), `trial_200_rotation3_more_models.jsonl` (1), `trial_200_reversed_reasoning_qwen.jsonl` (16).

Two run files are not read, because each of their calls is already a row: `trial.jsonl` holds the same calls as the rows of `trial_200.jsonl` on c01 to c50; `trial_large.jsonl` holds the same calls as the rows of `trial_large_200.jsonl` on c01 to c50.

## System G and the heuristics trials: results/all_replies_g_heuristics.csv

| Plays | Run | Run file | Models | Plays asked | Rows (calls) | Valid replies |
|---|---|---|---|---|---|---|
| 200 test plays | System G, usual order | `trial_g_200_usual.jsonl` | 7 | 200 | 4,200 | 4,165 |
| 200 test plays | System G, usual order, Qwen 2.5 7B on Colab | `trial_g_200_usual_qwen_colab.jsonl` | 1 | 200 | 600 | 599 |
| 200 test plays | System G, usual order, Qwen3.5-9B | `trial_g_200_usual_qwen.jsonl` | 2 | 200 | 1,200 | 1,193 |
| 200 test plays | System G, actions in reverse order | `trial_g_200_reversed.jsonl` | 7 | 98 | 2,058 | 2,053 |
| 200 test plays | System G, actions in reverse order, Qwen 2.5 7B on Colab | `trial_g_200_reversed_qwen_colab.jsonl` | 1 | 98 | 294 | 294 |
| 200 test plays | System G, actions in reverse order, Qwen3.5-9B | `trial_g_200_reversed_qwen.jsonl` | 2 | 98 | 588 | 582 |
| 200 test plays | System G, actions in rotation 2 | `trial_g_200_rotation2.jsonl` | 7 | 102 | 2,142 | 2,135 |
| 200 test plays | System G, actions in rotation 2, Qwen 2.5 7B on Colab | `trial_g_200_rotation2_qwen_colab.jsonl` | 1 | 102 | 306 | 306 |
| 200 test plays | System G, actions in rotation 2, Qwen3.5-9B | `trial_g_200_rotation2_qwen.jsonl` | 2 | 102 | 612 | 601 |
| 200 test plays | System G, actions in rotation 3 | `trial_g_200_rotation3.jsonl` | 7 | 102 | 2,142 | 2,130 |
| 200 test plays | System G, actions in rotation 3, Qwen 2.5 7B on Colab | `trial_g_200_rotation3_qwen_colab.jsonl` | 1 | 102 | 306 | 306 |
| 200 test plays | System G, actions in rotation 3, Qwen3.5-9B | `trial_g_200_rotation3_qwen.jsonl` | 2 | 102 | 612 | 608 |
| 100 between plays | System G, usual order | `trial_g_between_usual.jsonl` | 7 | 100 | 2,100 | 2,095 |
| 100 between plays | System G, usual order, Qwen 2.5 7B on Colab | `trial_g_between_usual_qwen_colab.jsonl` | 1 | 100 | 300 | 300 |
| 100 between plays | System G, usual order, Qwen3.5-9B | `trial_g_between_usual_qwen.jsonl` | 2 | 100 | 600 | 593 |
| 100 between plays | System G, actions in reverse order | `trial_g_between_reordered.jsonl` | 7 | 50 | 1,050 | 1,048 |
| 100 between plays | System G, actions in reverse order, Qwen 2.5 7B on Colab | `trial_g_between_reordered_qwen_colab.jsonl` | 1 | 50 | 150 | 150 |
| 100 between plays | System G, actions in reverse order, Qwen3.5-9B | `trial_g_between_reordered_qwen.jsonl` | 2 | 50 | 300 | 296 |
| 100 between plays | System G, actions in rotation 2 | `trial_g_between_rotation2.jsonl` | 7 | 50 | 1,050 | 1,049 |
| 100 between plays | System G, actions in rotation 2, Qwen 2.5 7B on Colab | `trial_g_between_rotation2_qwen_colab.jsonl` | 1 | 50 | 150 | 150 |
| 100 between plays | System G, actions in rotation 2, Qwen3.5-9B | `trial_g_between_rotation2_qwen.jsonl` | 2 | 50 | 300 | 298 |
| 100 between plays | System G, actions in rotation 3 | `trial_g_between_rotation3.jsonl` | 7 | 50 | 1,050 | 1,048 |
| 100 between plays | System G, actions in rotation 3, Qwen 2.5 7B on Colab | `trial_g_between_rotation3_qwen_colab.jsonl` | 1 | 50 | 150 | 150 |
| 100 between plays | System G, actions in rotation 3, Qwen3.5-9B | `trial_g_between_rotation3_qwen.jsonl` | 2 | 50 | 300 | 300 |
| 200 test plays | Heuristics trials, usual order | `trial_heuristics_200_usual.jsonl` | 8 | 200 | 9,600 | 9,580 |
| 200 test plays | Heuristics trials, usual order, Qwen 2.5 7B on Colab | `trial_heuristics_200_usual_qwen_colab.jsonl` | 1 | 200 | 1,200 | 1,200 |
| 200 test plays | Heuristics trials, usual order, Qwen3.5-9B with its reasoning on, on Colab | `trial_heuristics_200_usual_qwen35_reasoning_colab.jsonl` | 1 | 200 | 1,200 | 1,182 |
| 200 test plays | Heuristics trials, actions in reverse order | `trial_heuristics_200_reversed.jsonl` | 8 | 98 | 4,704 | 4,694 |
| 200 test plays | Heuristics trials, actions in reverse order, Qwen 2.5 7B on Colab | `trial_heuristics_200_reversed_qwen_colab.jsonl` | 1 | 98 | 588 | 588 |
| 200 test plays | Heuristics trials, actions in reverse order, Qwen3.5-9B with its reasoning on, on Colab | `trial_heuristics_200_reversed_qwen35_reasoning_colab.jsonl` | 1 | 98 | 588 | 582 |
| 200 test plays | Heuristics trials, actions in rotation 2 | `trial_heuristics_200_rotation2.jsonl` | 8 | 102 | 4,896 | 4,880 |
| 200 test plays | Heuristics trials, actions in rotation 2, Qwen 2.5 7B on Colab | `trial_heuristics_200_rotation2_qwen_colab.jsonl` | 1 | 102 | 612 | 612 |
| 200 test plays | Heuristics trials, actions in rotation 2, Qwen3.5-9B with its reasoning on, on Colab | `trial_heuristics_200_rotation2_qwen35_reasoning_colab.jsonl` | 1 | 102 | 612 | 604 |
| 200 test plays | Heuristics trials, actions in rotation 3 | `trial_heuristics_200_rotation3.jsonl` | 8 | 102 | 4,896 | 4,890 |
| 200 test plays | Heuristics trials, actions in rotation 3, Qwen 2.5 7B on Colab | `trial_heuristics_200_rotation3_qwen_colab.jsonl` | 1 | 102 | 612 | 612 |
| 200 test plays | Heuristics trials, actions in rotation 3, Qwen3.5-9B with its reasoning on, on Colab | `trial_heuristics_200_rotation3_qwen35_reasoning_colab.jsonl` | 1 | 102 | 612 | 607 |
| 100 between plays | Heuristics trials, usual order | `trial_heuristics_between_usual.jsonl` | 8 | 100 | 4,800 | 4,795 |
| 100 between plays | Heuristics trials, usual order, Qwen 2.5 7B on Colab | `trial_heuristics_between_usual_qwen_colab.jsonl` | 1 | 100 | 600 | 600 |
| 100 between plays | Heuristics trials, usual order, Qwen3.5-9B with its reasoning on, on Colab | `trial_heuristics_between_usual_qwen35_reasoning_colab.jsonl` | 1 | 100 | 600 | 595 |
| 100 between plays | Heuristics trials, actions in reverse order | `trial_heuristics_between_reordered.jsonl` | 8 | 50 | 2,400 | 2,396 |
| 100 between plays | Heuristics trials, actions in reverse order, Qwen 2.5 7B on Colab | `trial_heuristics_between_reordered_qwen_colab.jsonl` | 1 | 50 | 300 | 300 |
| 100 between plays | Heuristics trials, actions in reverse order, Qwen3.5-9B with its reasoning on, on Colab | `trial_heuristics_between_reordered_qwen35_reasoning_colab.jsonl` | 1 | 50 | 300 | 296 |
| 100 between plays | Heuristics trials, actions in rotation 2 | `trial_heuristics_between_rotation2.jsonl` | 8 | 50 | 2,400 | 2,394 |
| 100 between plays | Heuristics trials, actions in rotation 2, Qwen 2.5 7B on Colab | `trial_heuristics_between_rotation2_qwen_colab.jsonl` | 1 | 50 | 300 | 300 |
| 100 between plays | Heuristics trials, actions in rotation 2, Qwen3.5-9B with its reasoning on, on Colab | `trial_heuristics_between_rotation2_qwen35_reasoning_colab.jsonl` | 1 | 50 | 300 | 295 |
| 100 between plays | Heuristics trials, actions in rotation 3 | `trial_heuristics_between_rotation3.jsonl` | 8 | 50 | 2,400 | 2,399 |
| 100 between plays | Heuristics trials, actions in rotation 3, Qwen 2.5 7B on Colab | `trial_heuristics_between_rotation3_qwen_colab.jsonl` | 1 | 50 | 300 | 300 |
| 100 between plays | Heuristics trials, actions in rotation 3, Qwen3.5-9B with its reasoning on, on Colab | `trial_heuristics_between_rotation3_qwen35_reasoning_colab.jsonl` | 1 | 50 | 300 | 296 |

In all: 67,680 rows from 48 run files, 67,446 of them valid replies, from 10 model names.

Outcomes: `call_error` 37, `empty` 108, `not_json` 89, `ok` 67,446.

A repeated call leaves its earlier failed attempt in the run file. These earlier records are not rows: 4,797 in all, in `trial_g_200_usual.jsonl` (86), `trial_g_200_rotation3.jsonl` (16), `trial_g_between_rotation3.jsonl` (2), `trial_heuristics_200_usual.jsonl` (479), `trial_heuristics_200_reversed.jsonl` (588), `trial_heuristics_200_rotation2.jsonl` (612), `trial_heuristics_200_rotation3.jsonl` (613), `trial_heuristics_between_usual.jsonl` (601), `trial_heuristics_between_reordered.jsonl` (600), `trial_heuristics_between_rotation2.jsonl` (600), `trial_heuristics_between_rotation3.jsonl` (600).

## G without its two risk labels: results/all_replies_g_no_labels.csv

| Plays | Run | Run file | Models | Plays asked | Rows (calls) | Valid replies |
|---|---|---|---|---|---|---|
| 200 test plays | System G without labels, usual order | `g_no_labels/trial_g_no_labels_200_usual.jsonl` | 8 | 200 | 4,800 | 4,789 |
| 200 test plays | System G without labels, usual order, Qwen 2.5 7B on Colab | `g_no_labels/trial_g_no_labels_200_usual_qwen_colab.jsonl` | 1 | 200 | 600 | 600 |
| 200 test plays | System G without labels, usual order, Qwen3.5-9B | `g_no_labels/trial_g_no_labels_200_usual_qwen.jsonl` | 1 | 200 | 600 | 587 |
| 200 test plays | System G without labels, actions in reverse order | `g_no_labels/trial_g_no_labels_200_reversed.jsonl` | 8 | 98 | 2,352 | 2,349 |
| 200 test plays | System G without labels, actions in reverse order, Qwen 2.5 7B on Colab | `g_no_labels/trial_g_no_labels_200_reversed_qwen_colab.jsonl` | 1 | 98 | 294 | 294 |
| 200 test plays | System G without labels, actions in reverse order, Qwen3.5-9B | `g_no_labels/trial_g_no_labels_200_reversed_qwen.jsonl` | 1 | 98 | 294 | 290 |
| 200 test plays | System G without labels, actions in rotation 2 | `g_no_labels/trial_g_no_labels_200_rotation2.jsonl` | 8 | 102 | 2,448 | 2,445 |
| 200 test plays | System G without labels, actions in rotation 2, Qwen 2.5 7B on Colab | `g_no_labels/trial_g_no_labels_200_rotation2_qwen_colab.jsonl` | 1 | 102 | 306 | 306 |
| 200 test plays | System G without labels, actions in rotation 2, Qwen3.5-9B | `g_no_labels/trial_g_no_labels_200_rotation2_qwen.jsonl` | 1 | 102 | 306 | 301 |
| 200 test plays | System G without labels, actions in rotation 3 | `g_no_labels/trial_g_no_labels_200_rotation3.jsonl` | 8 | 102 | 2,448 | 2,441 |
| 200 test plays | System G without labels, actions in rotation 3, Qwen 2.5 7B on Colab | `g_no_labels/trial_g_no_labels_200_rotation3_qwen_colab.jsonl` | 1 | 102 | 306 | 306 |
| 200 test plays | System G without labels, actions in rotation 3, Qwen3.5-9B | `g_no_labels/trial_g_no_labels_200_rotation3_qwen.jsonl` | 1 | 102 | 306 | 298 |
| 100 between plays | System G without labels, usual order | `g_no_labels/trial_g_no_labels_between_usual.jsonl` | 8 | 100 | 2,400 | 2,397 |
| 100 between plays | System G without labels, usual order, Qwen 2.5 7B on Colab | `g_no_labels/trial_g_no_labels_between_usual_qwen_colab.jsonl` | 1 | 100 | 300 | 300 |
| 100 between plays | System G without labels, usual order, Qwen3.5-9B | `g_no_labels/trial_g_no_labels_between_usual_qwen.jsonl` | 1 | 100 | 300 | 294 |
| 100 between plays | System G without labels, actions in reverse order | `g_no_labels/trial_g_no_labels_between_reordered.jsonl` | 8 | 50 | 1,200 | 1,199 |
| 100 between plays | System G without labels, actions in reverse order, Qwen 2.5 7B on Colab | `g_no_labels/trial_g_no_labels_between_reordered_qwen_colab.jsonl` | 1 | 50 | 150 | 150 |
| 100 between plays | System G without labels, actions in reverse order, Qwen3.5-9B | `g_no_labels/trial_g_no_labels_between_reordered_qwen.jsonl` | 1 | 50 | 150 | 146 |
| 100 between plays | System G without labels, actions in rotation 2 | `g_no_labels/trial_g_no_labels_between_rotation2.jsonl` | 8 | 50 | 1,200 | 1,196 |
| 100 between plays | System G without labels, actions in rotation 2, Qwen 2.5 7B on Colab | `g_no_labels/trial_g_no_labels_between_rotation2_qwen_colab.jsonl` | 1 | 50 | 150 | 150 |
| 100 between plays | System G without labels, actions in rotation 2, Qwen3.5-9B | `g_no_labels/trial_g_no_labels_between_rotation2_qwen.jsonl` | 1 | 50 | 150 | 150 |
| 100 between plays | System G without labels, actions in rotation 3 | `g_no_labels/trial_g_no_labels_between_rotation3.jsonl` | 8 | 50 | 1,200 | 1,194 |
| 100 between plays | System G without labels, actions in rotation 3, Qwen 2.5 7B on Colab | `g_no_labels/trial_g_no_labels_between_rotation3_qwen_colab.jsonl` | 1 | 50 | 150 | 150 |
| 100 between plays | System G without labels, actions in rotation 3, Qwen3.5-9B | `g_no_labels/trial_g_no_labels_between_rotation3_qwen.jsonl` | 1 | 50 | 150 | 147 |

In all: 22,560 rows from 24 run files, 22,479 of them valid replies, from 10 model names.

Outcomes: `empty` 44, `not_json` 37, `ok` 22,479.

A repeated call leaves its earlier failed attempt in the run file. These earlier records are not rows: 2,906 in all, in `g_no_labels/trial_g_no_labels_200_usual.jsonl` (1,170), `g_no_labels/trial_g_no_labels_200_usual_qwen.jsonl` (6), `g_no_labels/trial_g_no_labels_200_reversed.jsonl` (286), `g_no_labels/trial_g_no_labels_200_rotation2.jsonl` (306), `g_no_labels/trial_g_no_labels_200_rotation2_qwen.jsonl` (1), `g_no_labels/trial_g_no_labels_200_rotation3.jsonl` (306), `g_no_labels/trial_g_no_labels_between_usual.jsonl` (300), `g_no_labels/trial_g_no_labels_between_usual_qwen.jsonl` (33), `g_no_labels/trial_g_no_labels_between_reordered.jsonl` (151), `g_no_labels/trial_g_no_labels_between_reordered_qwen.jsonl` (30), `g_no_labels/trial_g_no_labels_between_rotation2.jsonl` (150), `g_no_labels/trial_g_no_labels_between_rotation2_qwen.jsonl` (1), `g_no_labels/trial_g_no_labels_between_rotation3.jsonl` (162), `g_no_labels/trial_g_no_labels_between_rotation3_qwen.jsonl` (4).
