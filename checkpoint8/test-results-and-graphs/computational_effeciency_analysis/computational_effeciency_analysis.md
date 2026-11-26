# Computational efficiency analysis

The matching CSV aggregates 144,126 decision calls into 493 groups and includes six Colab session rows. The Python script reads [final_report_results.csv](../final_report_results.csv), the current name of the report export, and uses the same exclusions and model labels as [graphs.ipynb](../graphs.ipynb). It excludes retired models, Qwen 2.5 7B's replaced OpenRouter run in `trial_200.jsonl`, and the dedicated usual-order reruns. It retains failed calls and counts them with the report's `call_failed` flag.

Regenerate from this folder with `python3 computational_effeciency_analysis.py`. The script reads the existing checkout and writes the matching CSV.

| `scenario` | `legacy_scenario` | `scenario_label` |
|---|---|---|
| A | B | Test A — Game status |
| B | C | Test B — Game status + success probabilities |
| C | G without labels | Test C — Game status + success probabilities + expected points |
| D | B+H | Test D — Game status + six rules |
| E | C+H | Test E — Game status + success probabilities + six rules |
| F | D | Small Models Baseline |
| Large Models Baseline 1 | E | Large Models Baseline 1 |
| Large Models Baseline 2 | F | Large Models Baseline 2 |

## Time for one decision

Use `latency_s_median` for typical elapsed time and `latency_s_p90` for slower calls. Recorded elapsed times include any retries within the retained call record. `valid_latency_s_*` uses calls that passed the report's validity check. Colab can serve requests concurrently, so `inference_time_s_per_valid_decision` is elapsed session inference time divided by usable decisions. It measures throughput and can be much lower than the wait for a single reply.

For example, these are median seconds per attempted call on the same 200 test plays in usual order, with 600 calls per model and scenario. The scenario prompts and serving configurations differ.

| Model | Scenario | Platform | Median seconds |
|---|---|---|---:|
| qwen-2.5-7b-instruct | F | Colab | 0.63 |
| gemma-3-4b-it | F | OpenRouter | 1.11 |
| ministral-8b-2512 | F | OpenRouter | 1.36 |
| llama-3.1-8b-instruct | F | OpenRouter | 3.42 |
| gpt-5.6-sol | Large Models Baseline 1 | OpenRouter | 3.48 |
| claude-opus-5.5 | Large Models Baseline 1 | OpenRouter | 4.78 |
| gpt-5.6-sol | Large Models Baseline 2 | OpenRouter | 3.61 |
| claude-opus-5.5 | Large Models Baseline 2 | OpenRouter | 5.33 |

For comparisons, match `play_set` and `action_order` and check `platform` and `providers`. The large-model baselines cover usual order only. The CSV keeps runs and orders available for filtering. Each row's median and p90 are computed from its calls, with linear interpolation for p90. A pooled median or p90 requires the underlying call values.

## Reading the CSV

- `call_group` rows aggregate by scenario, play set, run file, model, and monitored session when applicable. Join to the plotting data using `scenario`, `play_set`, `run_file`, and `model_id`. For the Qwen3.5-9B heuristics restart, use the raw call timestamp to distinguish the two sessions at `2026-11-22T05:57:12+00:00`.
- `reasoning_tokens_*` and `valid_reasoning_tokens_*` summarize recorded reasoning tokens, with 129,240 call-level values across the full cohort. A recorded zero is a value. Blank statistics with `_n = 0` mean the source supplied no readings. `tokenizer_reasoning_tokens_*` contains the separate Gemma Colab tokenizer measurement for the whole session.
- `api_cost_usd_*` uses recorded per-call API cost. The total sums only calls with a recorded cost, and 122,928 calls have one. The CSV also includes attempts, provider and model metadata, parameter counts where available, and OpenRouter first-token and generation timing in milliseconds. The two provider timings overlap.
- `colab_session` rows hold shared measurements once. `measurement_session` links them to the call groups, and `scenarios_covered` lists the relevant report labels. Use the session rows' own denominators for normalized metrics. Summing session rows with their linked call groups would double-count the calls.
- Session metrics include GPU energy with and without idle power, peak GPU and system memory, idle and mean power, inference wall time, compute units, and Colab session cost. The Gemma session also records server time to first token, generation speed in tokens per second, and worker concurrency. Qwen 2.5 7B's Test C and the Qwen heuristics runs also have CodeCarbon GPU, estimated CPU and RAM energy, power, and tracking duration. CodeCarbon and the GPU monitor use different measurement windows.
- Colab energy and memory are available for five sessions. The first Qwen3.5-9B heuristics session lost its monitor files. Its restart has measurements for the final 238 calls. Qwen 2.5 7B's earlier L4 monitor covers 4,968 calls and excludes its earlier 200-play usual-order run. Its Test C run has a separate L4 monitor covering 2,256 calls. Tests D/E used an A100 for this model, so differences in elapsed time also reflect the GPU change. The hosted large-model baselines have no hardware energy or memory readings in this cohort.
- Colab session cost includes time the runtime was allocated, such as setup and idle time. Qwen 2.5 7B's heuristic session also has a peer-reported approximate job cost. Qwen3.5-9B's session costs use the balances reported in study-log entry 65, and the restart duration uses the session JSON. [Checkpoint7 study log](../../../checkpoint7/nfl-fourth-down/study_log.md)

Checkpoint7 also contains separate OpenRouter latency probes, token-price estimates, NFL4th batch timings, and CPU training and decision timings for logistic regression and gradient-boosted trees. Nimble and Tev1 have their own Colab measurements. Those experiments are outside the graph cohort. [Checkpoint7 results](../../../checkpoint7/nfl-fourth-down/results)
