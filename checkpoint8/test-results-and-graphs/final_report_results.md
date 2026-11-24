# Consolidated call results

`final_report_results.csv` contains 167,598 calls from 90 source run files, with 147 columns.
It retains all calls, including 2,452 failed/invalid replies, full response/reasoning text,
reported token/cost/timing fields, source provenance, reference values and available Colab metadata.
The November 22 update adds 4,512 reasoning-on Qwen3.5-9B heuristic calls: 2,256 each in
Tests D and E, including 55 invalid replies. Earlier response records and scores are retained.

## Current labels

| Previous checkpoint7 label | Current checkpoint8 label |
|---|---|
| B | Test A |
| C | Test B |
| G | Test C |
| B+H | Test D |
| C+H | Test E |
| D | Test F — Small Models Baseline |
| E | Large Models Baseline 1 |
| F | Large Models Baseline 2 |

The `system` field uses A–F for small models and the full large-baseline names.
`scenario_label` supplies a readable name. `legacy_system` and `legacy_run` preserve the
original identifiers. `run` uses the new label; `run_file`, condition codes, case IDs and
checkpoint7 files retain their original technical names for traceability. Test C retains
all its original inputs: component success probabilities, action-level expected points,
and need/capacity risk labels. Expected points are not conditional only on success.

## Rebuild

```sh
python3 checkpoint8/test-results-and-graphs/final_report_results.py
python3 checkpoint8/test-results-and-graphs/model_performance.py
```

The scripts read checkpoint7's call inventories and latest raw records; they do not call models.
Nimble/Tev1 paired action-scoring runs, pilots, and the standalone prototype experiment are
excluded. Reused prototype calls appear once. Historical retired models and dedicated reruns
remain archived in the full CSV but are filtered from the report graphs. The incomplete Qwen
API run remains archived alongside its Colab replacement. Failed attempts superseded by a later
record do not become extra rows. No standalone deterministic benchmark is invented as an LLM call.

Invalid replies have `call_failed=True`; absent measurements remain blank, not zero. `reference.*`
contains evaluation data, not necessarily information supplied to that model. `g_input.*` retains
new Test C's supplied expected points/risk context. The strict loss metric remains available,
but report performance graphs use valid replies only. No call-level difference columns exist.

Repeated `run_metadata.*` describes whole runs, not individual call measurements; do not sum it
across rows. For Qwen's heuristic runs, recorded whole-session cost includes idle time, while the
approximately $0.20 job share is stored separately as an estimate. Raw CodeCarbon metadata is
preserved. The large full CSV remains ignored by Git.
