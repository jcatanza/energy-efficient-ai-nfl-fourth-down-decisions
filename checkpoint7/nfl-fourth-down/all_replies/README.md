# Every model reply in three CSV files

Three files hold one row for each call to a language model in the NFL fourth-down study. Lu Zhu asked for this table on 13 November 2026.

| File | What it holds |
|---|---|
| `results/all_replies.csv` | Systems B to F, every run |
| `results/all_replies_g_heuristics.csv` | System G and the two heuristics trials, "B plus the heuristics" and "C plus the heuristics" |
| `results/all_replies_g_no_labels.csv` | System G without its two risk labels (condition `risk_no_labels`, 25 November 2026) |

Both files have the same columns. On 20 November 2026 they were 43 MB and 27 MB. One file would have been about 70 MB, over the 50 MB at which GitHub warns, so Joseph Catanzarite chose two files. The replies of G without its two risk labels went in a third file on 25 November 2026, so the second file keeps its rows for the scripts that read it. `build_all_replies.py` builds all three from the run files in `results/`, and `results/all_replies_runs.md` counts each run's rows, one section per file. To work with every reply, read the three files and stack their rows.

Here is one row, read in words. In the run "Gemma 4 26B A4B on Colab, 4-bit", the model saw play c01 in system B with seed 1. It chose a field goal, which is nfl4th's best action there, so the row gives up 0 points of win probability. The 600 valid system B rows of that run give up 0.35 points on average, the figure in `results/gemma4_colab_scores.md`.

Run this command from this folder's parent to rebuild both files:

    python all_replies/build_all_replies.py

The build checks itself against the scorers' own files. The small models' rows on c01 to c50 must equal `results/scored_calls.csv`, and the rows behind `results/scores_200.md` must equal `results/scored_calls_200.csv`. The build stops if any row differs, or if any call appears twice.

## The columns

| Column | What it holds |
|---|---|
| `plays` | The set of plays the run asked about: the 50 study plays (c01 to c50, the first 50 of the 200 test plays), the 200 test plays (c01 to c200) or the 100 between plays (b01 to b100). |
| `run` | The run's name. `results/all_replies_runs.md` lists every run with its counts. |
| `run_file` | The file in `results/` that holds the call's full record, including the reply's reason and full text. |
| `case_id` | The play's ID in the answer key, `cases_200/key.json` or `cases_between/key.json`. |
| `game_id`, `play_id` | The play's game and play numbers in the play-by-play data that `cases/build_cases.py` read to build the answer key. |
| `kind` | `close`, `between` or `clear`, from the gap between the two best actions' win probabilities: under 2 points, 2 to under 5, or 5 or more. |
| `quarter`, `quarter_seconds`, `ydstogo`, `yardline_100`, `score_differential` | The game situation in the prompt: the quarter, seconds left in it, yards needed for a first down, yards from the opponent's end zone, and the team's score minus the opponent's. |
| `actions_offered` | The actions the play offers, in alphabetical order. The prompt's order differs in some runs, and the run's name says which order it used. |
| `best` | nfl4th's best action: the offered action with the highest win probability. |
| `coach_action` | The action the coach chose in the real game. |
| `model_id` | The model's OpenRouter name. `qwen/qwen3.5-9b#reasoning-off` is Qwen3.5-9B with its reasoning switched off, run as a control. A Colab run uses the same name as OpenRouter, and the run's name says Colab. `bespokelabs/bespoke-nimble-9b` is Nimble, and `qwen/qwen3.5-9b#adapter-off` is its base model with Nimble's adapter switched off. `togethercomputer/tev1-4b-experimental` and `togethercomputer/tev1-0.8b-experimental` are Tev1 4B and Tev1 0.8B, and `qwen/qwen3.5-4b#tev1-prompt` and `qwen/qwen3.5-0.8b#tev1-prompt` are their base models, given the same prompt. |
| `system` | B, C or D for the small and reasoning models; E or F for Claude Opus 5.5 and GPT-5.6 Sol. In the second file, G for system G, and B+H and C+H for "B plus the heuristics" and "C plus the heuristics". In the third file, "G without labels". |
| `condition` | The code's name for what the prompt adds to the game situation. `none` (systems B and E) adds nothing. `components` (systems C and F) adds the chance of making the first down and of making the field goal. `full` (system D) adds nfl4th's win probability after each action. `risk` (system G) adds system C's probabilities, each action's expected points and the two risk labels. `heuristics_b` and `heuristics_c` add System H's six heuristics to the prompts of systems B and C. |
| `seed` | The call's random seed, 1, 2 or 3. Nimble, the Tev1 models and their base models score each prompt once, with no sampling, so their rows all have seed 1. |
| `outcome` | `ok` for a valid reply. Otherwise: `empty` (no text), `not_json` (no JSON object in the text), `missing_field` (no action or no reason), `bad_action` (an action the play does not offer), or `call_error` (the call failed after its retries). |
| `chosen` | The action a valid reply names; empty for an invalid reply. |
| `picked_best` | `True` when `chosen` is `best`; empty for an invalid reply. |
| `win_prob_given_up_pp` | nfl4th's win probability of `best` minus that of `chosen`, in percentage points. It is 0 when the reply picks the best action, and empty for an invalid reply. |
| `worst_offered_pp` | The win probability the worst offered action gives up. The reports' second figure counts an invalid reply as this. |
| `input_tokens`, `output_tokens`, `reasoning_tokens` | The tokens the server reported for the call. |
| `cost_usd` | What OpenRouter billed for the call, in US dollars. |
| `elapsed_s` | Seconds from the call's first try to its reply, timed by the computer that sent it. It includes any retries. |
| `attempts` | How many tries the call took. |
| `provider` | The company that served the call through OpenRouter. |
| `server` | The address the runner sent the call to. |
| `finish_reason` | Why the reply ended, as the server reported it: `stop` at its natural end, `length` at the token limit. |
| `timestamp` | When the runner wrote the record, in UTC. |
| `generation_id` | The ID the server gave the call. Records from 14 November 2026 on hold it; earlier ones leave it empty. |
| `openrouter_latency_ms` | OpenRouter's wait until the model wrote its first piece, thinking included, in milliseconds. OpenRouter calls only. |
| `openrouter_generation_time_ms` | OpenRouter's time for the whole call, in milliseconds. It overlaps the latency, so never add the two. |

An empty cell means the record has no value. The run "Reason before choice" and the small models' rows on c01 to c50 have no `cost_usd` and no `reasoning_tokens`. The Colab runs have no `cost_usd`, because OpenRouter did not serve them, and Qwen 2.5 7B on Colab also has no `reasoning_tokens`. A failed call has no tokens and no provider. Nimble's rows have input tokens and time only, because Nimble writes no text and runs without a server.

## Before averaging rows

1. **Choose the runs first.** The same model, play, condition and seed can appear in several runs. For example, "Systems B and C, usual order, asked again on 11 November" repeats calls of "Small models".
2. **Qwen 2.5 7B has two runs on the 200 test plays.** OpenRouter answered only 1,259 of its 1,800 calls, so `results/scores_200.md` uses its Colab run instead.
3. **The trial of 8 November is part of the 200-play run.** Its replies are the rows of "Small models" and of Qwen 2.5 7B on OpenRouter on c01 to c50. The large models' 50-play replies are the rows of "Large models" on c01 to c50.
4. **Llama 3.2 1B's rows stay in.** Its choices follow its random seed rather than the play. So the paper leaves it out of each group's average (study log entries 11 and 27).
5. **A pilot is a small trial run before the full run.** The four pilots asked 5, 5, 10 and 5 plays.
6. **The reversed runs of system G and the heuristics trials ask only the two-action plays.** A two-action play has only two orders, the usual one and its reverse. A three-action play's other orders are rotations 2 and 3. So the reversed runs ask 98 of the 200 test plays, and the rotations ask the other 102. The between plays' reversed files are named `reordered`.
7. **The heuristics trials leave out Qwen3.5-9B with its reasoning on** (study log entry 54). System G includes it.

## What is not in the files

- Each reply's reason, full text and reasoning text stay in the run files.
- The file leaves out `results/date_test.jsonl`, because it asks the models about game dates and makes no fourth-down decision.
- The file leaves out the baselines that use no language model. The trained models' choices are in `results/ml_baseline_choices.csv`, and `rules_page/score_rules_2026.py` scores the rules program.
- The judge's verdict on whether a reason argues for its choice is in `results/judged_replies.csv`. The facts check is in `results/facts_replies.csv`.
- Nimble's probability for each action stays in its run files in `results/colab_nimble/full/`, and `results/nimble_scores.md` scores the run. The Tev1 models' probabilities stay in `results/colab_tev1/full/`, and `results/tev1_scores.md` scores that run.
