#!/usr/bin/env bash
# The order test of the large models (design: equal_weights/order_test_design.md, fixed before
# any call). Claude Opus 5.5 and GPT-5.6 Sol, Large Models Baseline 1 (condition none) and
# Baseline 2 (condition components), all 300 plays once in one order other than the usual one,
# seed 1 only: reversed for the 148 two-action plays, the second rotation for the 152
# three-action plays. 1,200 calls; billed $6.36 on 27 November 2026 (Joseph Catanzarite's go,
# about 21:50 UTC). Scored by equal_weights/score_order_test.py.
#
# Usage: OPENROUTER_KEY_FILE=/path/to/key.json equal_weights/run_order_test_large.sh [--dry-run | --limit N]
# The key file is the JSON file that run_trial.py --key-file reads, holding OPENROUTER_API_KEY;
# or leave OPENROUTER_KEY_FILE unset and export OPENROUTER_API_KEY. A dry run needs neither.
#
# Each file is resumable: rerun the same command. Outputs go to results/order_test_large/,
# outside the results/trial_* names that Lu Zhu's scripts read. The first pass on 27 November
# ran 16 calls at once and stopped on OpenRouter HTTP 402 ("in_flight_budget_exhausted": each
# call reserves credit for its 16,000 possible output tokens); it was resumed with 8 at once,
# the default here (WORKERS=16 to change it).
set -euo pipefail
EXTRA=("$@")
STUDY="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
KEY_ARGS=()
[ -n "${OPENROUTER_KEY_FILE:-}" ] && KEY_ARGS=(--key-file "$OPENROUTER_KEY_FILE")
WORKERS="${WORKERS:-8}"
cd "$STUDY"
mkdir -p results/order_test_large
MODELS=(anthropic/claude-opus-5.5 openai/gpt-5.6-sol)
# The reversed file holds all 200 test plays; the test reverses only the 98 two-action ones.
TWO_ACTION_IDS=$(python3 -c "
import json
d = json.load(open('position/cases_reordered.json'))
cases = d if isinstance(d, list) else d.get('cases', d)
cases = list(cases.values()) if isinstance(cases, dict) else cases
print(' '.join(sorted(c['case_id'] for c in cases if len(c['actions']) == 2)))")
run() {  # cases file, output tag, then optional --case-ids ...
  local cases="$1" tag="$2"; shift 2
  local out="results/order_test_large/trial_order_test_${tag}_large.jsonl"
  local resume=(); [ -s "$out" ] && resume=(--resume)
  echo "=== $(date -u +%H:%M:%S) UTC  $tag -> $out"
  uvx -q --with-requirements ../../tests/requirements.txt python run_trial.py \
    --cases "$cases" --output "$out" --conditions none components --seeds 1 \
    --models "${MODELS[@]}" --workers "$WORKERS" "${KEY_ARGS[@]}" "${resume[@]}" "$@" "${EXTRA[@]}"
}
run position/cases_reordered.json 200_reversed --case-ids $TWO_ACTION_IDS
run position/cases_rotation2.json 200_rotation2
run cases_between/cases_reordered.json between_reordered
run cases_between/cases_rotation2.json between_rotation2
echo "=== $(date -u +%H:%M:%S) UTC  order test done"
