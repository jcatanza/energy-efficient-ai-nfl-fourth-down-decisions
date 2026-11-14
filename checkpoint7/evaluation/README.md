# Checkpoint 7 system evaluation

This folder turns `WORKFLOW_DECOMPOSITION_AND_VALIDATION.md` into reproducible mechanical checks. It reads the 200-play call-level CSV produced by the NFL scorer and reports:

- schema-valid rate with invalid replies retained in the denominator;
- decision loss with a 95% range produced by redrawing whole games;
- strict decision loss, with invalid replies counted as the worst offered action;
- best-action agreement and repeat stability;
- performance against the registered fixed baseline;
- the numeric-use diagnostic for the condition that supplies win probabilities; and
- the smallest passing model over several critical values; and
- action-order sensitivity from the repository's pre-specified balanced-position analysis.

Run the 200-play scorer first, then the system evaluation:

```powershell
py checkpoint7/nfl-fourth-down/scores_200/score_200.py
py checkpoint7/evaluation/evaluate_system.py
```

The evaluator reads `checkpoint7/nfl-fourth-down/results/scored_calls_200.csv` and the case-to-game mappings in `cases_200/key.json` by default. It computes the always-try fixed baseline from that key and reads model sizes from `models/model_facts.json`; neither value is duplicated in the evaluation specification. Reliability and threshold decisions use the strict invalid-reply policy: an invalid reply receives the worst offered action, and a model passes a critical value only when the upper end of that strict whole-game 95% range lies below the value. These decisions are labeled as before adjustment until the team registers the family for the Holm adjustment. Use path overrides only for an explicitly identified sensitivity or regression run.

The action-order table reads `nfl-fourth-down/results/order_balanced_bc.md`, which is produced by `position/score_balanced.py`. That registered analysis averages each play across all applicable action positions before applying the same whole-game range and primary reliability gate.

The outputs are `results/system_evaluation.json` and `results/system_evaluation.md` in this folder.

The thresholds in `evaluation_spec.json` are proposals pending team approval. Changing them creates a new specification version. The script deliberately reports evidence fidelity, missing-information recall, rationale support and reference-answer validation as `not_evaluated`; those gates require review labels and must not be inferred from action scores.
