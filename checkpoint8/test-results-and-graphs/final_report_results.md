# Consolidated decision results

`final_report_results.csv` contains 95,850 decision-call rows from 36 checkpoint7 run files,
with 129 columns. There are 2,024 failed/invalid replies. The CSV uses UTF-8 with a BOM
for spreadsheet compatibility and standard CSV quoting for multiline replies.

Rebuild from the repository root:

```sh
python3 checkpoint8/export_results.py
```

## Scope and row selection

- Excludes Nimble, Tev1, and their paired base-model action-scoring experiments.
- Excludes pilots and the standalone 50-play reason-first experiment.
- Original prototype calls reused in the 200-play study remain included once. The copied
  `trial.jsonl` and `trial_large.jsonl` files are not read separately.
- Retains order variations, genuine reruns, retired models' historical calls, and the
  incomplete Qwen OpenRouter run as well as its Colab replacement. Filter `run_file`,
  `run`, `model_id`, and `model_retired` before computing final-report aggregates.
- Each source file contributes its latest record per model/case/condition/seed, matching
  checkpoint7's scorers. Earlier failed records superseded by retries are not separate rows.
  The retained record's `attempts` field is preserved as originally recorded.
- Judge calls, date quizzes, and non-LLM baselines are separate kinds of observations and
  are not decision-call rows in this export. System A's reference probabilities are included
  in the `reference.*` columns rather than artificial LLM-call rows.

## Fields

All columns of checkpoint7's `results/all_replies.csv` are retained, plus the union of
every original top-level field in the included raw records. This includes rationale,
raw output, available reasoning text, call errors, decoding parameters, prompt hash,
code version, token counts, provider, cost, timestamps, and latency measurements.
Original raw values take precedence over the consolidated CSV where they overlap.

Nested raw objects are preserved as JSON cells and also expanded into dotted column names,
such as `decoding_params.temperature`. Lists remain JSON cells. Blank means missing or
not applicable, never an assumed zero. No missing cost or energy has been estimated.

`reference.*` includes all answer-key fields, including game state, action win probabilities,
component probabilities, gaps, and recomputed probabilities. These are evaluation reference
data; they were not necessarily supplied in the model's prompt.

Available Gemma Colab run metadata is expanded under `run_metadata.*`, including GPU/runtime,
energy, memory, compute units, and run costs. These values describe the whole run and repeat
on its rows: **do not sum them across calls**. `run_metadata_source` identifies the source.
GPU-monitor time series and aggregate score/judge tables remain in checkpoint7; they are
not per-call measurements. API model energy is unavailable.

## Failure flag

- `call_failed=True`: the source records a call error, the reply's `outcome` is not `ok`,
  or the recorded decision is missing/not among the actions offered for that play.
- `call_failed=False`: a schema-valid reply with a valid offered decision.
- `decision_valid` independently checks the recorded action against the reference's offered
  actions. A reply with a valid action but missing rationale can still have `call_failed=True`
  because the experiment required both fields.
- `failure_reason` preserves the outcome category, or identifies an invalid/missing decision.
- Choosing a valid but suboptimal action is **not** a failed call; decision quality is
  recorded by `picked_best` and `win_prob_given_up_pp`.

## Verification

The exporter verifies source timestamps, unique within-run call identities, exclusion counts,
raw-field coverage, row counts, failure counts, and lossless CSV round-tripping of every
original raw field, including multiline text. It does not rerun any model or alter checkpoint7.
