**NFL fourth-down study: what changed after the Phase 3 addendum**

Joseph Catanzarite, with Claude Sonnet as research partner. 13 November 2026, for Ian, the project supervisor, and the team.

**Note, 19 November 2026:** This summary was sent before the team began calling System H's six rules "heuristics" on 17 November. Here, "rules" and "the rules page" mean those six heuristics and the page that states them. The text below is unchanged.

**Note, 10 December 2026:** Two more models, Llama 3.2 3B and Command R7B, left the study on 15 November, two days after this summary was sent. The paper keeps four small non-reasoning models. For them, 99.5% of 2,717 wrong choices come with a reason that argues for the choice, not 99.3% of 4,610 ([`results/judge_200_scores.md`](../results/judge_200_scores.md)). Louis Pierre's second labels cover 16 reasons from these models, not 27. On those 16, the judge agrees with Joseph on 15 and with Louis on 11, and Joseph and Louis agree on 12 ([`results/judge_scores.md`](../results/judge_scores.md)).

A program that follows six plain-word rules now chooses better than every language model we tested except Claude Opus 5.5. Each saw only the game situation. "Points given up" below is the win probability a choice loses against nfl4th's best action, in percentage points, on the 200 test plays of 2026. No test of chance compared these figures.

| Who chooses, given only the game situation | Points given up per play |
|---|---|
| Claude Opus 5.5 | 0.16 |
| The program that follows the rules page | 0.26 |
| GPT-5.6 Sol | 0.28 |
| Gemma 4 26B A4B, the best small model | 0.33 |

Lu Zhu, who is building system G, asked on 13 November for every raw result in one CSV file. That file holds runs the team has not yet seen explained. After the addendum of 11 November, we tested the order of the actions and added 100 plays of a kind the study lacked. We also ran two models on Colab, checked the judge again and wrote the rules page. Every figure here leaves out Llama 3.2 1B, whose choices follow its random seed rather than the play.

## The order of the actions

Every earlier prompt listed trying for a first down first. So we asked the small models again with the actions in other orders. A figure balanced for order counts each action in each place equally often, so the pull of a place cancels out. For a play with three actions, that takes three orders, one with each action first.

Balanced for order, the success probabilities still help the five small non-reasoning models in this test. System C gives up 0.60 points fewer than system B (95% range 0.30 to 0.90). A model is reliable when the top of its 95% range stays under 1 point. Ministral 8B was the one small non-reasoning model that looked reliable in system C. Balanced for order, it gives up 0.88 (0.62 to 1.19), so it is not reliable. Gemma 4 26B A4B stays reliable with the actions reversed.

## The between plays

The 200 test plays hold 100 close plays and 100 clear ones. Real 2026 games not nearly decided hold 1,542 fourth downs: 851 close, 538 between and 153 clear. A between play is one where the two best actions differ by 2 to 5 points. So we built 100 between plays, and four models answered them in 9,000 calls costing $0.72.

With the between plays included and each score re-averaged to the real mix of plays, Gemma 3 4B is reliable in no system. Gemma 4 26B A4B stays reliable, giving up 0.30 points in B, 0.23 in C and 0.00 in D. Balanced for order and re-averaged, Ministral 8B is reliable in system C at 0.55 points, but we chose that re-averaging after seeing the results.

## Two runs on Colab

Ian asked whether a small model on a laptop could stand in for a foundation model, and what each costs in energy. Gemma 4 26B A4B with 4-bit weights takes 17.2 GB, which fits a 32 GB MacBook. On a Colab A100 it gave up 0.35 points in B, 0.31 in C and 0.00 in D. It is as reliable as the 16-bit model on OpenRouter. Its 1,800 calls took 20.5 minutes and 0.051 watt-hours per valid decision above the card's idle power.

The second run tests Nimble (Bespoke-Nimble-9B), a small add-on to the open-weights model Qwen3.5-9B. It writes no text: it gives a probability to each allowed action. Joseph ran it on 13 November. We score it next, and its rows join the CSV file then.

## The judge

A second model, gpt-oss-120b, reads each model's reason and names the action the reason argues for. A wrong choice is any action other than nfl4th's best. On the 200 test plays, a wrong choice almost always comes with a reason that argues for it. That holds for 99.3% of the small non-reasoning models' 4,610 wrong choices.

Hand labels check the judge. Where it and the smaller gpt-oss-20b disagree, the hand labels side with gpt-oss-120b 5 times in 6. Louis Pierre made a second set of hand labels for sheet 2, which holds the judge's doubtful cases. On its 27 reasons from models still in the study, the judge agrees with Joseph on 24 and with Louis on 20. Joseph and Louis agree with each other on 21, so careful readers often disagree about these reasons too.

## The rules page

Each of the six rules names one action for one situation, such as "On 4th and 2 or 3, try for the first down." We wrote them from nfl4th's best actions on the 3,355 plays of 2025. On 2014 to 2024, which the rules did not come from, the program gives up 0.22 points. We froze the text and then scored the program once on the 300 plays of 2026: it gives up 0.24.

No model has read the rules page yet. Lu sees the plan first, because a small trial run would add the rules page to the system B prompt, next to her system G.

## Lu's CSV file

The file holds 68,204 rows, one for each model call, and pull request #90 adds it to checkpoint8 with a guide to every column. Every figure in this note comes from study log entries 21 to 36 in `checkpoint7/nfl-fourth-down/study_log.md`.

Before averaging rows, choose the runs, because the same model, play, condition and seed can appear in more than one run. Qwen 2.5 7B's OpenRouter rows on the 200 plays carry their own run name, because the scores use its Colab run instead. Llama 3.2 1B's rows stay in the file for the record.
