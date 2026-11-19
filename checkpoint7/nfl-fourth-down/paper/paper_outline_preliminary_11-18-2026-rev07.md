# NFL Fourth-Down Study: preliminary paper outline, rev7

Joseph Catanzarite, with Claude Sonnet as research partner. 18 November 2026 (UTC), revision 7.

This draft gives each section of the paper its job, its writer and a first page budget. The team settles the open writers at the 19 November meeting. The budgets assume ACL 2027's 8-page limit for a long paper.

The team picks the venue at the same meeting. Ian proposed three: ACL 2027 in Kyoto, KDD 2027 in San Jose and the EMC2-12 workshop at AAAI-27 in Montréal. Another venue changes only the budgets. References and appendices fall outside the 8 pages.

## The question the paper answers

Can a small language model choose the best fourth-down action as well as a large one? The paper also asks whether splitting the decision into its parts helps the small model. Ian's three hypotheses frame it:

1. **H1:** small models match large ones.
2. **H2:** decomposition helps, so a small model given the success probabilities beats the same model given the game situation alone.
3. **H3:** small models cost less in tokens, money, time and energy.

nfl4th, a published model of fourth-down decisions, gives the reference action for every play.

## The sections

| Section | Writer | What it holds | Pages |
|---|---|---|---|
| 1. Introduction | Open | The question, the three hypotheses, why small models matter (they can run on a laptop), and the main findings | 0.75 |
| 2. Related Work | Open | nfl4th, and work on the uncertainty in fourth-down decisions; language models as decision makers; the decision models Nimble and Tev1 | 0.5 |
| 3. Methodology | Joseph Catanzarite (draft 10 exists) | The plays, the systems, the repeated replies, the reliability test, the Holm adjustment and the count of repeated reasons | 1.5 |
| 4. Implementation and Deployment of the Pipeline | Louis Pierre | How the study's steps run as one pipeline, and how the team deploys it | 0.5 |
| 5. Further work by Louis Pierre | Louis Pierre | Any additional work he wants to add; he chooses the topic and title | 0.25 |
| 6. The JSON Case Format and System G | Lu Zhu | The JSON case format, and system G, which adds each action's expected points and two labels for the game situation: the need to take risk and the capacity to absorb it, each low, neutral or high | 0.75 |
| 7. Further work by Lu Zhu | Lu Zhu | Any additional work she wants to add; she chooses the topic and title | 0.25 |
| 8. Further work by Joseph Catanzarite | Joseph Catanzarite | Any additional work he wants to add; he chooses the topic and title | 0.25 |
| 9. Results | Open | Table 4, system G's three tables, the paired comparisons, the baselines, efficiency, and the checks of the models' written reasons | 1.75 |
| 10. Discussion | Open | What the results mean for each hypothesis | 0.75 |
| 11. Limitations | Open | What the study cannot show | 0.5 |
| 12. Next Steps | Ian, Lu, Louis, and Joseph | The work that follows this paper | 0.25 |
| 13. Appendices | Shared | The full tables and the proofs | outside the 8 |

Section 5, 7 or 8 drops out if its writer adds nothing, and its pages go to Results. The Methodology draft is longer than its budget, so it gets cut once the venue is set.

## What each section rests on

1. **Methodology** covers the 200 test plays and the 100 between plays of the 2026 season. It weights them to the real mix of 2026 plays. Each model answers every prompt three times. Most model+systems also answer with the actions in every order. A model+system, one model in one system, is reliable when it passes the reliability test after the Holm adjustment. Each claim has its own Holm count: Table 4 has one, and each of system G's three questions has one. H2's paired comparisons, C minus B and D minus B, share one. H1's ten equivalence tests, each model in system C against Claude Opus 5.5 in system E, share one too. The paper states the broad idea that extra information helps only as a conclusion, with no p-value of its own.
2. **Results** opens with Table 4, the reliability test that counts. It holds 35 results: 34 model+systems and System H, the program that follows six written heuristics. After the Holm adjustment, 22 are reliable: 21 model+systems and System H.
   - **H1:** Gemma 4 26B A4B gives up 0.22 points in system C. Claude Opus 5.5 gives up 0.16 in system E, and GPT-5.6 Sol 0.25. The equivalence test asks whether a small model in C comes within 0.25 points per play of Claude Opus 5.5 in E. Only Gemma 4 26B A4B does, after the Holm adjustment: it gives up 0.06 more points per play (95% range 0.01 to 0.13). The other nine give up 0.28 to 0.86 more.
   - **H2:** with the game situation alone (system B), no small model without reasoning is reliable. With the success probabilities added (system C), Gemma 3 4B and Ministral 8B are reliable. The paired comparisons test H2 directly, in one Holm count of 20. Seven of the 10 models give up less win probability in system C than in system B, beyond luck (an adjusted p-value under 0.05). Eight models give up less in system D than in B, and two (Gemma 3 4B and Llama 3.1 8B) give up more, beyond luck. Gemma 3 4B passes in C but not in B, yet its own difference, −0.15 (−0.29 to −0.02), is within luck.
   - **System G:** all ten models are reliable in G. After the Holm adjustment, G improves on system C for eight of them. Expected points alone is a benchmark, not a language model. On every play, it takes the action with the highest expected points and ignores the risk labels. Eight of the ten models in G give up more than expected points alone, and none gives up less.
   - **Baselines:** System A takes nfl4th's best action, so it gives up 0 by construction. System H and a trained model, gradient-boosted trees, use no language model. Both learned from nfl4th's choices, so they are benchmarks, not tests of the hypotheses. In the heuristics trials, System H is the mark that a model given the same heuristics must reach.
   - **H3:** every run records tokens, cost and latency. Figures 4 and 5 plot quality against model size and against cost. Energy exists only for the Colab runs, read from the graphics card's own power counter.
   - **The models' written reasons:** a judge model checks whether each reason argues for the model's own choice. A count shows how often a model repeats a reason word for word across plays. Human labels check the judge.
3. **Discussion** reads each hypothesis against Table 4 and system G's three tables. It also covers the order effect: some models lean toward the action listed first.
4. **Limitations** include these:
   - nfl4th is itself a model, with its own uncertainty.
   - Some choices of method came after the study knew the 200-play results, and the paper names each one.
   - Three models left the study: Llama 3.2 1B, Llama 3.2 3B and Command R7B.
   - The figures average valid replies only.
5. **Next Steps** lists the structured-claims rerun, the change-the-situation test and weight-space programming. It adds training on text, a wider survey of decision models, a run on a MacBook, and energy measured with CodeCarbon.
6. **Appendices** explain how the study chose the plays and why three models left. They also hold the Bonferroni and Holm adjustments, the full table of repeated reasons and System H's six heuristics.

ACL also requires its responsible NLP research checklist, a form about the paper's data, models and risks.

## Still to do before 19 November

1. Figures 4 and 5 need redrawing from Table 4.
2. System G's replies join the table of all replies and the count of repeated reasons.
3. The heuristics trials, "B plus the heuristics" and "C plus the heuristics", finished on the eight OpenRouter models on 17 November. Qwen 2.5 7B's run on Colab and the scoring of all nine models remain.
