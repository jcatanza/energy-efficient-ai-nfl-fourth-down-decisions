# Against "always try for a first down"

Trying for a first down is the best action on 23 of the 50 plays, and most replies choose it. A model that always tried would give up 2.17 points of win probability without reading the situation. `always_try.py` compares each model and condition with that rule.

It reports the share of valid replies that try for a first down and one play-by-play test per model and condition. The test is the sign-flip test that `score_trial.py` uses against a random pick. The Holm adjustment runs over these 21 tests. These rules were fixed before the results were seen.

```bash
python baseline/always_try.py
```

The script writes `results/always_try_scores.md`. It reads only `results/trial.jsonl` and `cases/key.json`, and it makes no call over the network.
