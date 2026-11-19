# System G run: plan and cost (16 November 2026, UTC)

Joseph Catanzarite, with Claude Sonnet as research partner.

System G gives a small model system C's prompt plus three things from Lu's code of 12 to 14 November (`checkpoint8/risk_assessment`, commit 63a3b3d): each action's expected points, the need to take risk, and the capacity to absorb risk. Lu asked Joseph to run it on all 300 plays.

## What G's prompt adds, on play c33

System C's prompt ends its estimates with two lines. G adds the lines marked +. The definition and the reasons are Lu's text, word for word.

```
Estimates from a statistical model:
- Chance of making the first down: 23%
- Chance the field goal is good: 88%
+ - Expected points after a try for a first down: 1.19
+ - Expected points after a field goal: 2.63
+
+ Expected points definition: Expected signed points from the next scoring event before the current half ends; positive favors the deciding team.
+
+ Risk assessment from fixed rules:
+ - Need to take risk: high. Trailing by 4 points with 0:22 left in the 4th quarter (at most 300); limited time creates high catch-up pressure.
+ - Capacity to absorb risk: low. After conceding 7 points, the team would trail by 11; no lead would remain to protect.
```

## Calls

Each model answers each play 3 times, as in systems B, C and D.

| What it counts | Calls per model |
|---|---|
| Usual order only: 300 plays × 3 | 900 |
| Other orders, from the same order files as the Qwen run | 1,356 |
| Every order | 2,256 |

## Models and cost

The 10 small models in the study. The cost per call is each model's mean in system C, from the committed runs; G's longer prompt adds about 10%.

| Model | Cost per call in C (US dollars) | Every order | Usual order only |
|---|---|---|---|
| Qwen3.5-9B, reasoning on | 0.000889 | $2.21 | $0.88 |
| Gemma 4 26B | 0.000329 | $0.82 | $0.33 |
| Granite 4.2 8B | 0.000265 | $0.66 | $0.26 |
| Nemotron 3 Nano 30B | 0.000150 | $0.37 | $0.15 |
| gpt-oss-20b | 0.000101 | $0.25 | $0.10 |
| Ministral 8B | 0.000042 | $0.10 | $0.04 |
| Qwen3.5-9B, reasoning off | 0.000037 | $0.09 | $0.04 |
| Gemma 3 4B | 0.000020 | $0.05 | $0.02 |
| Llama 3.1 8B | 0.000019 | $0.05 | $0.02 |
| **Nine models on OpenRouter** | | **$4.60** | **$1.84** |
| Qwen 2.5 7B, on Colab like its other runs | Colab units | not yet estimated | not yet estimated |

OpenRouter credit was $8.19 at 12:51 UTC. The Qwen run needs about $1.30 more, which leaves about $6.90. G in every order leaves about $2.30.

## Steps

1. Make G's inputs for the 100 between plays with Lu's scripts. Her case builder reads only the 200 test plays today. All 100 between plays are from 2026 and have the success chances her code needs.
2. Add G to every case file: usual order, reversed, and the two rotations. G's lines follow the order of the actions in each file.
3. Add G as a fourth condition in the runner, then test it, review it at high effort and open a PR.
4. Run a pilot of 30 calls, Llama 3.1 8B on 10 plays, for under one cent. Check that every reply parses.
5. Start the full run after the Qwen run ends. The reasoning Qwen sets the time: 2,256 calls at 2.3 to 4.5 a minute take 8 to 16 hours.
6. Score G and rebuild Table 4. Ten G rows join its Holm count, which grows from 35 to 45.

## Decisions for Joseph

1. Choose every order or usual order only. Recommended: every order, because Table 4 balances for order and Lu's page shows a large position bias.
2. Approve the prompt lines above.
3. Run Qwen 2.5 7B on Colab, like its other runs, so its C and G rows share a host.
4. Accept the Holm count of 45, with G's ten rows in Table 4.
