# Checkpoint 7 system evaluation

Specification: `0.1-draft` (proposed_pending_team_approval).
Invalid replies count as the worst offered action. The minimum schema-valid rate is 95%.
The fixed baseline is computed from the 200-play key: always trying for a first down gives up 2.57 points.

This report applies mechanical gates only. A system cannot receive an overall pass until the manual evidence and reference-validation gates are labeled.

## Component results

| Model | Condition | Valid | Valid-reply deficit (95% range) | Strict deficit (95% range) | Best-action share | Repeat agreement | Response gate | Beats fixed baseline | Numeric-use gate (strict; before adjustment, usual order) |
|---|---|---:|---:|---:|---:|---:|---|---|---|
| llama-3.2-3b-instruct | Game situation plus actions' success probabilities | 598/600 (99.7%) | 2.46 (1.92 to 3.05) | 2.46 (1.93 to 3.05) | 51.8% | 78.2% | pass | pass | not applicable |
| llama-3.2-3b-instruct | Game situation plus actions' win probabilities | 600/600 (100.0%) | 2.15 (1.70 to 2.63) | 2.15 (1.70 to 2.63) | 48.3% | 96.0% | pass | pass | fail |
| llama-3.2-3b-instruct | Game situation only | 600/600 (100.0%) | 2.58 (2.05 to 3.13) | 2.58 (2.05 to 3.13) | 43.8% | 91.7% | pass | fail | not applicable |
| gemma-3-4b-it | Game situation plus actions' success probabilities | 600/600 (100.0%) | 1.51 (1.14 to 1.91) | 1.51 (1.14 to 1.91) | 59.8% | 99.0% | pass | pass | not applicable |
| gemma-3-4b-it | Game situation plus actions' win probabilities | 600/600 (100.0%) | 1.09 (0.80 to 1.40) | 1.09 (0.80 to 1.40) | 63.2% | 99.2% | pass | pass | fail |
| gemma-3-4b-it | Game situation only | 600/600 (100.0%) | 1.57 (1.18 to 1.97) | 1.57 (1.18 to 1.97) | 57.0% | 99.3% | pass | pass | not applicable |
| qwen-2.5-7b-instruct | Game situation plus actions' success probabilities | 600/600 (100.0%) | 1.00 (0.65 to 1.40) | 1.00 (0.65 to 1.40) | 74.8% | 95.7% | pass | pass | not applicable |
| qwen-2.5-7b-instruct | Game situation plus actions' win probabilities | 600/600 (100.0%) | 1.64 (1.23 to 2.08) | 1.64 (1.23 to 2.08) | 58.2% | 97.0% | pass | pass | fail |
| qwen-2.5-7b-instruct | Game situation only | 600/600 (100.0%) | 2.60 (1.91 to 3.39) | 2.60 (1.91 to 3.39) | 51.2% | 95.5% | pass | fail | not applicable |
| command-r7b-12-2024 | Game situation plus actions' success probabilities | 600/600 (100.0%) | 1.87 (1.39 to 2.39) | 1.87 (1.39 to 2.39) | 53.0% | 97.3% | pass | pass | not applicable |
| command-r7b-12-2024 | Game situation plus actions' win probabilities | 600/600 (100.0%) | 2.53 (1.95 to 3.13) | 2.53 (1.95 to 3.13) | 43.3% | 99.2% | pass | pass | fail |
| command-r7b-12-2024 | Game situation only | 600/600 (100.0%) | 2.53 (1.94 to 3.14) | 2.53 (1.94 to 3.14) | 43.8% | 98.5% | pass | pass | not applicable |
| llama-3.1-8b-instruct | Game situation plus actions' success probabilities | 592/600 (98.7%) | 0.85 (0.56 to 1.19) | 0.94 (0.64 to 1.29) | 73.0% | 91.7% | pass | pass | not applicable |
| llama-3.1-8b-instruct | Game situation plus actions' win probabilities | 588/600 (98.0%) | 2.09 (1.61 to 2.61) | 2.19 (1.71 to 2.70) | 48.2% | 93.8% | pass | pass | fail |
| llama-3.1-8b-instruct | Game situation only | 592/600 (98.7%) | 1.84 (1.41 to 2.29) | 1.94 (1.51 to 2.40) | 53.3% | 92.3% | pass | pass | not applicable |
| granite-4.2-8b | Game situation plus actions' success probabilities | 600/600 (100.0%) | 1.01 (0.70 to 1.38) | 1.01 (0.70 to 1.38) | 68.8% | 92.2% | pass | pass | not applicable |
| granite-4.2-8b | Game situation plus actions' win probabilities | 599/600 (99.8%) | 0.00 (0.00 to 0.00) | 0.02 (0.00 to 0.05) | 99.8% | 99.8% | pass | pass | pass |
| granite-4.2-8b | Game situation only | 599/600 (99.8%) | 2.08 (1.59 to 2.61) | 2.10 (1.60 to 2.63) | 50.3% | 93.8% | pass | pass | not applicable |
| ministral-8b-2512 | Game situation plus actions' success probabilities | 600/600 (100.0%) | 0.58 (0.32 to 0.92) | 0.58 (0.32 to 0.92) | 76.5% | 96.2% | pass | pass | not applicable |
| ministral-8b-2512 | Game situation plus actions' win probabilities | 600/600 (100.0%) | 0.23 (0.14 to 0.35) | 0.23 (0.14 to 0.35) | 83.0% | 95.5% | pass | pass | pass |
| ministral-8b-2512 | Game situation only | 600/600 (100.0%) | 2.54 (1.94 to 3.16) | 2.54 (1.94 to 3.16) | 44.3% | 97.7% | pass | pass | not applicable |
| qwen3.5-9b | Game situation plus actions' success probabilities | 599/600 (99.8%) | 0.73 (0.50 to 1.00) | 0.75 (0.51 to 1.01) | 72.8% | 91.0% | pass | pass | not applicable |
| qwen3.5-9b | Game situation plus actions' win probabilities | 600/600 (100.0%) | 0.00 (0.00 to 0.00) | 0.00 (0.00 to 0.00) | 99.7% | 99.7% | pass | pass | pass |
| qwen3.5-9b | Game situation only | 600/600 (100.0%) | 0.99 (0.72 to 1.29) | 0.99 (0.72 to 1.29) | 72.5% | 88.2% | pass | pass | not applicable |
| qwen3.5-9b#reasoning-off | Game situation plus actions' success probabilities | 592/600 (98.7%) | 0.74 (0.50 to 1.04) | 0.80 (0.56 to 1.10) | 74.8% | 85.8% | pass | pass | not applicable |
| qwen3.5-9b#reasoning-off | Game situation plus actions' win probabilities | 583/600 (97.2%) | 0.07 (0.01 to 0.15) | 0.23 (0.12 to 0.35) | 95.5% | 95.5% | pass | pass | pass |
| qwen3.5-9b#reasoning-off | Game situation only | 591/600 (98.5%) | 1.67 (1.13 to 2.29) | 1.78 (1.23 to 2.41) | 68.3% | 87.0% | pass | pass | not applicable |
| gpt-oss-20b | Game situation plus actions' success probabilities | 599/600 (99.8%) | 0.99 (0.73 to 1.27) | 1.00 (0.75 to 1.28) | 67.0% | 90.2% | pass | pass | not applicable |
| gpt-oss-20b | Game situation plus actions' win probabilities | 600/600 (100.0%) | 0.00 (0.00 to 0.00) | 0.00 (0.00 to 0.00) | 100.0% | 100.0% | pass | pass | pass |
| gpt-oss-20b | Game situation only | 599/600 (99.8%) | 1.91 (1.46 to 2.41) | 1.93 (1.48 to 2.43) | 62.0% | 82.7% | pass | pass | not applicable |
| gemma-4-26b-a4b-it | Game situation plus actions' success probabilities | 600/600 (100.0%) | 0.23 (0.12 to 0.39) | 0.23 (0.12 to 0.39) | 84.5% | 95.7% | pass | pass | not applicable |
| gemma-4-26b-a4b-it | Game situation plus actions' win probabilities | 599/600 (99.8%) | 0.00 (0.00 to 0.00) | 0.02 (0.00 to 0.05) | 99.8% | 99.8% | pass | pass | pass |
| gemma-4-26b-a4b-it | Game situation only | 599/600 (99.8%) | 0.33 (0.18 to 0.58) | 0.33 (0.18 to 0.58) | 82.0% | 95.0% | pass | pass | not applicable |
| nemotron-3-nano-30b-a3b | Game situation plus actions' success probabilities | 598/600 (99.7%) | 1.36 (1.05 to 1.71) | 1.37 (1.06 to 1.72) | 61.3% | 88.8% | pass | pass | not applicable |
| nemotron-3-nano-30b-a3b | Game situation plus actions' win probabilities | 599/600 (99.8%) | 0.00 (0.00 to 0.00) | 0.02 (0.00 to 0.07) | 99.8% | 99.8% | pass | pass | pass |
| nemotron-3-nano-30b-a3b | Game situation only | 600/600 (100.0%) | 0.99 (0.74 to 1.26) | 0.99 (0.74 to 1.26) | 65.5% | 91.8% | pass | pass | not applicable |
| claude-opus-5.5 | Game situation plus actions' success probabilities | 600/600 (100.0%) | 0.21 (0.12 to 0.31) | 0.21 (0.12 to 0.31) | 85.0% | 97.8% | pass | pass | not applicable |
| claude-opus-5.5 | Game situation only | 600/600 (100.0%) | 0.16 (0.09 to 0.24) | 0.16 (0.09 to 0.24) | 86.0% | 98.2% | pass | pass | not applicable |
| gpt-5.6-sol | Game situation plus actions' success probabilities | 600/600 (100.0%) | 0.27 (0.17 to 0.39) | 0.27 (0.17 to 0.39) | 82.0% | 97.0% | pass | pass | not applicable |
| gpt-5.6-sol | Game situation only | 600/600 (100.0%) | 0.28 (0.17 to 0.41) | 0.28 (0.17 to 0.41) | 82.2% | 97.7% | pass | pass | not applicable |

## Threshold sensitivity (before adjustment, usual order)

These provisional results use the strict invalid-reply policy and are not Holm-adjusted. A blank result means no tested model passes both the response-reliability gate and the stated critical value.

| Condition | Critical value | Smallest passing model | Size (billions) |
|---|---:|---|---:|
| Game situation only | 0.5 | none | - |
| Game situation only | 1.0 | gemma-4-26b-a4b-it | 25.805936206 |
| Game situation only | 1.5 | qwen3.5-9b | 9.653104368 |
| Game situation only | 2.0 | gemma-3-4b-it | 4.300079472 |
| Game situation plus actions' success probabilities | 0.5 | gemma-4-26b-a4b-it | 25.805936206 |
| Game situation plus actions' success probabilities | 1.0 | ministral-8b-2512 | 8.91802624 |
| Game situation plus actions' success probabilities | 1.5 | qwen-2.5-7b-instruct | 7.615616512 |
| Game situation plus actions' success probabilities | 2.0 | gemma-3-4b-it | 4.300079472 |
| Game situation plus actions' win probabilities | 0.5 | granite-4.2-8b | 8.79159296 |
| Game situation plus actions' win probabilities | 1.0 | granite-4.2-8b | 8.79159296 |
| Game situation plus actions' win probabilities | 1.5 | gemma-3-4b-it | 4.300079472 |
| Game situation plus actions' win probabilities | 2.0 | gemma-3-4b-it | 4.300079472 |

## Action-order sensitivity

These results use the repository's pre-specified balanced-order analysis before a Holm adjustment: each play is averaged across every applicable action position. A change means that balancing positions reverses the provisional pass/fail conclusion at the primary critical value.

| Model | Condition | Balanced-order valid-reply deficit (95% range) | Primary gate (before adjustment) | Changes usual-order conclusion |
|---|---|---:|---|---|
| llama-3.2-3b-instruct | Game situation only | 2.35 (1.89 to 2.83) | fail | no |
| llama-3.2-3b-instruct | Game situation plus actions' success probabilities | 2.02 (1.65 to 2.42) | fail | no |
| gemma-3-4b-it | Game situation only | 1.68 (1.28 to 2.09) | fail | no |
| gemma-3-4b-it | Game situation plus actions' success probabilities | 1.34 (1.00 to 1.70) | fail | no |
| command-r7b-12-2024 | Game situation only | 2.52 (1.94 to 3.10) | fail | no |
| command-r7b-12-2024 | Game situation plus actions' success probabilities | 2.18 (1.68 to 2.71) | fail | no |
| llama-3.1-8b-instruct | Game situation only | 2.06 (1.72 to 2.46) | fail | no |
| llama-3.1-8b-instruct | Game situation plus actions' success probabilities | 1.34 (1.06 to 1.65) | fail | no |
| ministral-8b-2512 | Game situation only | 2.15 (1.66 to 2.65) | fail | no |
| ministral-8b-2512 | Game situation plus actions' success probabilities | 0.88 (0.62 to 1.19) | fail | yes |

## Manual gates

- `evidence_fidelity`: **not evaluated** (labels not supplied).
- `missing_information_recall`: **not evaluated** (labels not supplied).
- `rationale_supports_selected_action`: **not evaluated** (labels not supplied).
- `reference_answer_validation`: **not evaluated** (labels not supplied).
