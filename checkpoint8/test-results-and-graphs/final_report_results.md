# Consolidated decision results

`final_report_results.csv` contains 122,478 decision-call rows from 66 checkpoint7 run files,
with 139 columns. There are 2,329 failed/invalid replies. The CSV uses UTF-8 with a BOM
for spreadsheet compatibility and standard CSV quoting for multiline replies.

Rebuild from the repository root:

```sh
python3 checkpoint8/test-results-and-graphs/final_report_results.py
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
- Includes 22,560 System G calls from 24 raw files: ten models, each with 300 plays,
  three seeds, and balanced action orders. There are 22,449 valid and 111 failed/invalid G
  calls. G is condition `risk`; both Qwen3.5-9B reasoning-on/off runs are now included.
- The exporter supplements upstream `all_replies.csv` directly with available `trial_g_*.jsonl`
  files. It skips filenames already incorporated upstream, so a later rebuild does not double
  count G. Latest-record selection includes gpt-oss-20b's final successful retries and preserves
  the remaining 37 call errors.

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

G's additional inputs are exposed as `g_input.*`: expected points by action and need/capacity
risk labels and explanations, from `system_g/g_inputs.json`. They are supplied context,
not additional reference win probabilities.

Qwen 2.5 7B's G metadata combines the upstream GPU-monitor calculation with the human-reported
1.57 compute units at $0.10/unit in study log entry 48. The resulting $0.157 covers the entire
Colab session including setup, whereas recorded energy covers the calls only. The session cost
per valid reply is a repeated run average; the per-call API billing field remains blank.
`run_metadata.cost_scope` and `run_metadata.energy_scope` document this distinction.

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

## Latest Qwen update

Added 4,068 Qwen3.5-9B reasoning-on B/C/D reordered calls and 4,512 G calls
for Qwen3.5-9B reasoning on/off. These 8,580 additions include 235 invalid replies.
All previously exported calls and failure flags remain intact.
