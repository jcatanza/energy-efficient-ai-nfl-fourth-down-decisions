# Checkpoint 7 system evaluation

This folder turns `WORKFLOW_DECOMPOSITION_AND_VALIDATION.md` into reproducible mechanical checks. It reads the call-level CSV produced by the NFL scorer and reports:

- schema-valid rate with invalid replies retained in the denominator;
- strict decision loss, with invalid replies counted as the worst offered action;
- best-action agreement and repeat stability;
- performance against the registered fixed baseline;
- the numeric-use diagnostic for the condition that supplies win probabilities; and
- the smallest passing model over several critical values.

Run the existing scorer first, then the system evaluation:

```powershell
py checkpoint7/nfl-fourth-down/score_trial.py
py checkpoint7/evaluation/evaluate_system.py
```

The outputs are `results/system_evaluation.json` and `results/system_evaluation.md` in this folder.

The thresholds in `evaluation_spec.json` are proposals pending team approval. Changing them creates a new specification version. The script deliberately reports evidence fidelity, missing-information recall, rationale support and reference-answer validation as `not_evaluated`; those gates require review labels and must not be inferred from action scores.
