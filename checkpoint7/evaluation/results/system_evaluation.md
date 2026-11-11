# Checkpoint 7 system evaluation

Specification: `0.1-draft` (proposed_pending_team_approval).
Invalid replies count as the worst offered action. The minimum schema-valid rate is 95%.

This report applies mechanical gates only. A system cannot receive an overall pass until the manual evidence and reference-validation gates are labeled.

## Component results

| Model | Condition | Valid | Strict deficit | Best-action share | Repeat agreement | Response gate | Beats fixed baseline | Numeric-use gate |
|---|---|---:|---:|---:|---:|---|---|---|
| llama-3.2-1b-instruct | Game situation plus actions' success probabilities | 122/150 (81.3%) | 3.80 | 41.3% | 62.0% | fail | fail | not applicable |
| llama-3.2-1b-instruct | Game situation plus actions' win probabilities | 143/150 (95.3%) | 3.28 | 40.7% | 69.3% | pass | fail | fail |
| llama-3.2-1b-instruct | Game situation only | 109/150 (72.7%) | 4.49 | 32.7% | 39.3% | fail | fail | not applicable |
| llama-3.2-3b-instruct | Game situation plus actions' success probabilities | 150/150 (100.0%) | 2.33 | 51.3% | 82.0% | pass | fail | not applicable |
| llama-3.2-3b-instruct | Game situation plus actions' win probabilities | 150/150 (100.0%) | 1.85 | 49.3% | 96.7% | pass | pass | fail |
| llama-3.2-3b-instruct | Game situation only | 150/150 (100.0%) | 2.61 | 42.0% | 92.7% | pass | fail | not applicable |
| gemma-3-4b-it | Game situation plus actions' success probabilities | 150/150 (100.0%) | 1.89 | 56.0% | 98.7% | pass | pass | not applicable |
| gemma-3-4b-it | Game situation plus actions' win probabilities | 150/150 (100.0%) | 0.93 | 62.0% | 98.7% | pass | pass | pass |
| gemma-3-4b-it | Game situation only | 150/150 (100.0%) | 1.40 | 57.3% | 98.7% | pass | pass | not applicable |
| qwen-2.5-7b-instruct | Game situation plus actions' success probabilities | 150/150 (100.0%) | 0.95 | 76.7% | 98.0% | pass | pass | not applicable |
| qwen-2.5-7b-instruct | Game situation plus actions' win probabilities | 150/150 (100.0%) | 1.25 | 63.3% | 98.0% | pass | pass | fail |
| qwen-2.5-7b-instruct | Game situation only | 150/150 (100.0%) | 2.30 | 50.0% | 98.7% | pass | fail | not applicable |
| command-r7b-12-2024 | Game situation plus actions' success probabilities | 150/150 (100.0%) | 1.78 | 56.7% | 96.7% | pass | pass | not applicable |
| command-r7b-12-2024 | Game situation plus actions' win probabilities | 150/150 (100.0%) | 2.04 | 48.0% | 98.0% | pass | pass | fail |
| command-r7b-12-2024 | Game situation only | 150/150 (100.0%) | 2.30 | 46.0% | 98.0% | pass | fail | not applicable |
| llama-3.1-8b-instruct | Game situation plus actions' success probabilities | 148/150 (98.7%) | 1.18 | 71.3% | 93.3% | pass | pass | not applicable |
| llama-3.1-8b-instruct | Game situation plus actions' win probabilities | 148/150 (98.7%) | 2.14 | 47.3% | 97.3% | pass | pass | fail |
| llama-3.1-8b-instruct | Game situation only | 148/150 (98.7%) | 1.74 | 54.0% | 94.0% | pass | pass | not applicable |
| ministral-8b-2512 | Game situation plus actions' success probabilities | 150/150 (100.0%) | 0.91 | 73.3% | 98.7% | pass | pass | not applicable |
| ministral-8b-2512 | Game situation plus actions' win probabilities | 150/150 (100.0%) | 0.20 | 82.7% | 94.0% | pass | pass | pass |
| ministral-8b-2512 | Game situation only | 150/150 (100.0%) | 2.03 | 48.7% | 97.3% | pass | pass | not applicable |

## Threshold sensitivity

A blank result means no tested model passes both the response-reliability gate and the stated critical value.

| Condition | Critical value | Smallest passing model | Size (billions) |
|---|---:|---|---:|
| Game situation only | 0.5 | none | - |
| Game situation only | 1.0 | none | - |
| Game situation only | 1.5 | gemma-3-4b-it | 4.3 |
| Game situation only | 2.0 | gemma-3-4b-it | 4.3 |
| Game situation plus actions' success probabilities | 0.5 | none | - |
| Game situation plus actions' success probabilities | 1.0 | qwen-2.5-7b-instruct | 7.6 |
| Game situation plus actions' success probabilities | 1.5 | qwen-2.5-7b-instruct | 7.6 |
| Game situation plus actions' success probabilities | 2.0 | gemma-3-4b-it | 4.3 |
| Game situation plus actions' win probabilities | 0.5 | ministral-8b-2512 | 8.8 |
| Game situation plus actions' win probabilities | 1.0 | gemma-3-4b-it | 4.3 |
| Game situation plus actions' win probabilities | 1.5 | gemma-3-4b-it | 4.3 |
| Game situation plus actions' win probabilities | 2.0 | llama-3.2-3b-instruct | 3.21 |

## Manual gates

- `evidence_fidelity`: **not evaluated** (labels not supplied).
- `missing_information_recall`: **not evaluated** (labels not supplied).
- `rationale_supports_selected_action`: **not evaluated** (labels not supplied).
- `reference_answer_validation`: **not evaluated** (labels not supplied).
