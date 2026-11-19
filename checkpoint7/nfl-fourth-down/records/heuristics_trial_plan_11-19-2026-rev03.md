# The heuristics trials: a scaled-down plan (17 November 2026, UTC), revision 2

**Status, 19 November 2026:** Joseph Catanzarite approved revision 2 of this plan on 17 November 2026. The trials ran that day on the eight OpenRouter models, and Qwen 2.5 7B's run on Colab remains. This copy adds only this line; the plan below is unchanged.

This is a draft for Joseph's approval, and nothing runs until he approves it. Every time and cost comes from system G's records, because G makes exactly as many calls per model as each trial would. Revision 2 adds "C plus the heuristics", moves gpt-oss-20b off DeepInfra, and gives each model its own driver.

## The trials

1. **"B plus the heuristics"** gives a model system B's prompt plus System H's six heuristics, in the frozen text of the heuristics page. The model and System H then have the same information: the game situation and the heuristics.
2. **"C plus the heuristics"** gives a model system C's prompt plus the same heuristics. It asks whether the heuristics still help a model that already has the success probabilities.
3. **The plays** are all 300: the 200 test plays and the 100 between plays. Each prompt comes in every order of the actions, and each model answers it three times. That makes 2,256 calls per model in each trial, as in system G.
4. **The models** are nine of the ten models of systems B to D, listed in the table below. Qwen 2.5 7B runs on Colab, and the other eight run on OpenRouter.
5. **The plan leaves out Qwen3.5-9B with its reasoning on.** That model needs 9.4 hours per trial with 8 calls at once. It could come back if its hosts accept 32 calls at once, which a short test run can check. It would then take about 2.4 hours per trial.

## Hosts

Each model keeps the hosts of its runs in systems B to D, except gpt-oss-20b. In system G, DeepInfra refused 52 of gpt-oss-20b's calls at first (HTTP 429), and 37 never succeeded. So gpt-oss-20b moves to DekaLLM at bf16, the only other host that serves it at the same precision. Its trial replies then come from a different host than its replies in B and C, and the paper says so. DeepInfra stays the first host for Gemma 3 4B, Llama 3.1 8B and Qwen3.5-9B with its reasoning off. It served all three in G without a failure.

## Time and cost

| Model | Median time per call in G | Hours per trial, 8 calls at once | Billed cost per trial in G |
|---|---|---|---|
| Qwen3.5-9B, reasoning on (left out) | 92.0 s | 9.40 | $1.74 |
| Gemma 4 26B A4B | 12.1 s | 1.25 | $0.63 |
| Granite 4.2 8B | 8.0 s | 0.76 | $0.41 |
| gpt-oss-20b | 4.0 s | 0.69 | $0.15 |
| Qwen3.5-9B, reasoning off | 3.4 s | 0.38 | $0.13 |
| Gemma 3 4B | 3.4 s | 0.30 | $0.07 |
| Llama 3.1 8B | 3.6 s | 0.29 | $0.03 |
| Nemotron 3 Nano 30B A3B | 2.3 s | 0.22 | $0.26 |
| Ministral 8B | 1.4 s | 0.13 | $0.14 |
| Qwen 2.5 7B, on a Colab A100 | 0.8 s | about 0.25 for the session | about $0.16 |

Each "hours" figure is the sum of that model's call times in G, divided by the 8 calls the runner sends at once. For G's seven fast OpenRouter models, this method gives 3.65 hours, and the real run took 3.95 hours, about 8% more.

- **One shared queue, as in G:** the eight OpenRouter models need 4.02 hours per trial by this method. Both trials would take about 8.7 hours with the 8% added.
- **One driver per model and per trial:** each driver sends its own 8 calls at once. The run then lasts as long as its slowest model. Gemma 4 26B A4B is the slowest, at 1.25 hours, so both trials would take about 1.4 hours. That needs each host to accept 16 calls at once for one model, and a short test run checks it first.
- **Cost:** about $1.82 per trial at G's prices, so about $3.64 for both. Each new prompt is about 250 tokens longer than its system's, so the cost may reach about $4 to $5. Qwen 2.5 7B adds about 30 minutes of a Colab A100 card, at about $0.30.

## The questions, fixed before the runs

As for system G, each question supports its own claim, so each has its own Holm count.

1. **Is each model reliable in "B plus the heuristics"?** The count holds nine tests, one-sided at level 0.025, as in Table 4. System H's own test stays in Table 4.
2. **Do the heuristics help in B?** Each test takes a model's value in "B plus the heuristics" minus its value in B, play by play. The count holds nine tests, two-sided at level 0.05.
3. **Does a model match System H?** Each test takes a model's value in "B plus the heuristics" minus System H's value, play by play. The count holds nine tests, two-sided at level 0.05.
4. **Is each model reliable in "C plus the heuristics"?** The count holds nine tests, one-sided at level 0.025.
5. **Do the heuristics help in C?** Each test takes a model's value in "C plus the heuristics" minus its value in C, play by play. The count holds nine tests, two-sided at level 0.05.

"C plus the heuristics" gets no comparison with System H. A model in it has the success probabilities, which System H lacks, so the two do not have the same information.

The paper states once that System H's heuristics came from nfl4th's choices, and that nfl4th scores every reply.

## Preparation, before any run

1. A builder writes the two new prompts into every case file, in every order, as system G's builder did.
2. The runner gets two new conditions and gpt-oss-20b's new host, with tests.
3. A small script starts one driver per model and per trial.
4. A pilot, a small trial run of a few calls per model, checks that the replies parse. It also checks that each host accepts 16 calls at once.
5. A code review comes next, and then a pull request.
