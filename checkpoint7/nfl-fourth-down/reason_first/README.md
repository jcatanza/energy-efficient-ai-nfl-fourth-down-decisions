# Reason first: does asking for the reason before the action change the decisions?

The main trial's prompts end with the reply form `{"recommended_action": ..., "rationale": ...}`,
so each model writes its action before its reason. The reason can then only justify a choice
already made. This rerun asks for `{"rationale": ..., "recommended_action": ...}` instead and
changes nothing else: the same 50 plays, three conditions, seven models, three seeds and
temperature 0.7, 3,150 calls in all.

## Files

| File | What it does |
|---|---|
| `../cases/make_reason_first.py` | Writes `../cases/cases_reason_first.json` from `cases.json`, swapping the two fields in each prompt's reply form. |
| `compare.py` | Pairs each reason-first reply with the main-trial reply of the same model, play, condition and seed; writes `../results/reason_first_scores.md`. |
| `../results/trial_reason_first.jsonl` | The 3,150 reason-first calls. |
| `../results/judge_reason_first.jsonl` | One judge run over the 2,998 valid reason-first replies. |
| `../results/judge_scores_reason_first.md` | "Argues for choice" for the reason-first replies. |
| `../results/facts_scores_reason_first.md` | The facts check for the reason-first replies. |

## Rerunning

From `checkpoint7/nfl-fourth-down/`, with the OpenRouter key in a JSON file:

```bash
python cases/make_reason_first.py
python run_trial.py --cases cases/cases_reason_first.json --output results/trial_reason_first.jsonl --key-file PATH
python judge/judge_reasons.py --trial results/trial_reason_first.jsonl --output results/judge_reason_first.jsonl --runs 1 --key-file PATH
python reason_first/compare.py
python judge/score_judge.py --judge results/judge_reason_first.jsonl --trial results/trial_reason_first.jsonl --tag reason_first
python facts/score_facts.py --trial results/trial_reason_first.jsonl --cases cases/cases_reason_first.json --tag reason_first
```

The trial cost about $0.08 and the judge run about $0.07 at the November 2026 prices. The tests
are in `tests/test_nfl_reason_first.py`.
