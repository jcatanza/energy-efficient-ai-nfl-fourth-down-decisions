# Systems E and F: the large models

Ian's systems E and F ask the same question as systems B and C, but of large proprietary models. System E gives the game situation only, and system F adds the actions' success probabilities. The models are Claude Opus 5.5 (on Anthropic) and GPT-5.6 Sol (on OpenAI). `run_trial.py` lists their settings: no temperature, because neither model accepts one, and a limit of 16,000 output tokens, because both reason before they answer.

The replies are in `results/trial_large.jsonl`: 2 models × 50 plays × 2 conditions × 3 runs, 600 calls. A 20-call pilot is in `results/trial_large_pilot.jsonl`.

```bash
python run_trial.py --models anthropic/claude-opus-5.5 openai/gpt-5.6-sol \
  --conditions none components --output results/trial_large.jsonl --key-file KEY.json
python large/score_large.py
```

The scorer writes `results/large_scores.md`. It reports decisions, cost and time, and 10 paired tests with the Holm adjustment. The tests were chosen after a first, unadjusted look at the scores.
