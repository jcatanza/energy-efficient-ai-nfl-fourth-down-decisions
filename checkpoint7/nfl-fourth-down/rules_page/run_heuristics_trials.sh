#!/usr/bin/env bash
# The two heuristics trials, "B plus the heuristics" and "C plus the heuristics" (conditions
# heuristics_b and heuristics_c; study log entry 54), on the eight OpenRouter models of the plan.
# Qwen 2.5 7B runs them on Colab, and Qwen3.5-9B with its reasoning on is left out.
#
# One driver per model runs in the background, so the run lasts as long as its slowest model.
# Each driver sends WORKERS calls at once (default 16: 8 for each trial) and writes its own
# files, one per order, so no two drivers write to one file. Each driver goes through the orders
# as system G's run did: the usual order of the 200 test plays and of the 100 between plays; the
# reversed order of the 98 two-action test plays; rotations 2 and 3 of the 102 three-action test
# plays; and the three other orders of the between plays. Seeds 1 to 3, so 2,256 calls per model
# in each trial. Each model keeps the host of its replies in systems B and C, with two changes
# for these runs (--pin): gpt-oss-20b moves from DeepInfra, which refused 52 of its system G
# calls at first, to DekaLLM at bf16; Granite 4.2 8B loses its DeepInfra fallback. All 4,522 of
# Granite's B and C replies came from CoreWeave, and on DeepInfra its plain B replies reasoned
# about 2.5 times longer (a median of 2,572 output tokens against 1,020; check of 17 November).
# While CoreWeave refuses calls, they fail and a later --resume round sends them again.
#
# Usage, from checkpoint7/nfl-fourth-down:
#   KEY=/path/to/openrouter_key.json NFL_DATA=/path/to/data bash rules_page/run_heuristics_trials.sh [MODEL ...]
#   PILOT=1 KEY=... bash rules_page/run_heuristics_trials.sh      # 16 calls per model
# PILOT=1 sends 8 test plays in the usual order, seed 1, both trials, all at once, into
# results/heuristics/pilot/. It checks that the replies parse and that each host accepts 16
# calls at once.
set -euo pipefail
cd "$(dirname "$0")/.."
KEY=${KEY:?set KEY to the JSON file that holds OPENROUTER_API_KEY}
NFL_DATA=${NFL_DATA:?set NFL_DATA to the nfl4th data folder}
export NFL_DATA
WORKERS=${WORKERS:-16}
PILOT=${PILOT:-0}
MODELS=("$@")
if [ ${#MODELS[@]} -eq 0 ]; then
  MODELS=(
    google/gemma-4-26b-a4b-it
    ibm-granite/granite-4.2-8b
    openai/gpt-oss-20b
    qwen/qwen3.5-9b#reasoning-off
    google/gemma-3-4b-it
    meta-llama/llama-3.1-8b-instruct
    nvidia/nemotron-3-nano-30b-a3b
    mistralai/ministral-8b-2512
  )
fi
OUT=results/heuristics
[ "$PILOT" = 1 ] && OUT=results/heuristics/pilot
mkdir -p "$OUT"
TWO_ACTION_IDS=$(python3 -I -c "import json; d=json.load(open('position/cases_reordered.json')); print(' '.join(c['case_id'] for c in d['cases'] if len(c['actions'])==2))")

drive() {
  local model=$1 slug=${1//[\/#]/_}
  local pin=()
  case $model in
    openai/gpt-oss-20b) pin=(--pin openai/gpt-oss-20b=dekallm/bf16) ;;
    ibm-granite/granite-4.2-8b) pin=(--pin ibm-granite/granite-4.2-8b=coreweave/bf16) ;;
  esac
  run() {
    local part=$1; shift
    echo "=== $(date -u +%FT%TZ) $model $part"
    uvx --with-requirements ../../tests/requirements.txt \
      python run_trial.py --key-file "$KEY" --resume --workers "$WORKERS" \
      --models "$model" "${pin[@]}" --conditions heuristics_b heuristics_c \
      --output "$OUT/trial_heuristics_${part}_${slug}.jsonl" "$@" ||
      echo "=== $(date -u +%FT%TZ) $model $part FAILED (exit $?); a later --resume round repeats it"
  }
  if [ "$PILOT" = 1 ]; then
    run 200_usual --cases cases_200/cases.json --seeds 1 --case-ids c01 c02 c03 c04 c05 c06 c07 c08
    return
  fi
  run 200_usual --cases cases_200/cases.json
  run between_usual --cases cases_between/cases.json
  # shellcheck disable=SC2086  # the IDs are separate arguments
  run 200_reversed --cases position/cases_reordered.json --case-ids $TWO_ACTION_IDS
  run 200_rotation2 --cases position/cases_rotation2.json
  run 200_rotation3 --cases position/cases_rotation3.json
  run between_reordered --cases cases_between/cases_reordered.json
  run between_rotation2 --cases cases_between/cases_rotation2.json
  run between_rotation3 --cases cases_between/cases_rotation3.json
  echo "=== $(date -u +%FT%TZ) $model finished"
}

for model in "${MODELS[@]}"; do
  slug=${model//[\/#]/_}
  drive "$model" > "$OUT/log_${slug}.txt" 2>&1 &
  echo "started $model (log $OUT/log_${slug}.txt)"
done
wait
echo "=== all drivers finished $(date -u +%FT%TZ) ==="
