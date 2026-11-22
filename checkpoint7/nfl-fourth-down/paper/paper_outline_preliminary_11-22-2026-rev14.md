# NFL Fourth-Down Study: preliminary paper outline, rev14

Joseph Catanzarite, with Claude Sonnet as research partner. 22 November 2026 (UTC), revision 14.

**Working title:** Can a Small Language Model Match a Large Language Model on NFL Fourth-Down Decisions With More Information in Its Prompt?

This draft gives each section of the paper its job, its writer and a first page budget. At the 18 November meeting, Lu Zhu took the Results draft and the part of Methodology on System G. The team has still to choose the other open writers. The budgets assume AAAI-27's format: 7 pages of content, and up to 2 more pages for references only.

The venue is not yet confirmed. Ian proposed three: ACL 2027 in Kyoto, KDD 2027 in San Jose and the EMC2-12 workshop at AAAI-27 in Montréal. At the 18 November meeting, Lu Zhu, Louis Pierre and Joseph Catanzarite leaned toward EMC2-12, because Japan is out of reach financially. On 22 November Joseph Catanzarite proposed EMC2-12's format, and Ian confirms the venue on 25 November. EMC2-12 states no page limit of its own and follows AAAI's rules, so the budgets use AAAI's.

AAAI puts extra technical material in a separate supplementary document, outside the 7 pages, and any ethics statement inside them. The workshop's own site gives 25 December 2026 as the deadline for papers, and its EasyChair page gives 8 January 2027.

## Draft abstract

Can a small language model that can run on a laptop choose fourth-down actions in American football as well as a large language model? We give ten small models and two large models 300 fourth-down plays from the 2026 NFL season. On each play, a model chooses to try for a first down, kick a field goal or punt. nfl4th, a published decision model, scores each choice by the win probability it gives up. The models answer in systems that add information step by step: the game situation alone, then the chances of success, then nfl4th's win probabilities. Other systems add expected points with two risk labels. A Holm adjustment covers 34 tests, one for each model in each system. After it, 21 of the 34 reliably give up less than one percentage point of win probability per play. One small model, Gemma 4 26B A4B, comes within 0.25 points of Claude Opus 5.5, at about a twentieth of its cost per decision. The chances of success help seven of the ten small models. With expected points and the risk labels, all ten are reliable. Added to the game situation, six written heuristic rules help eight of the ten small models. Four models then give up at most 0.02 points per play more than the program that follows those rules, by their 95% ranges. One model, Qwen 2.5 7B, repeats a written reason from another play, word for word, in 15.6% of its replies.

## The question the paper answers

Can a small language model choose the best fourth-down action as well as a large one? The paper also asks whether splitting the decision into its parts helps the small model. Ian's three hypotheses frame it:

1. **H1:** small models match large ones.
2. **H2:** decomposition helps, so a small model given the success probabilities beats the same model given the game situation alone.
3. **H3:** small models cost less in tokens, money, time and energy.

nfl4th, a published model of fourth-down decisions, gives the reference action for every play.

## The sections

| Section | Writer | What it holds | Pages |
|---|---|---|---|
| Abstract | Open (a draft is above) | The question, the method in one sentence, and the main findings with their figures | Part of page 1 |
| 1. Introduction | Open | The question, the three hypotheses, why small models matter (they can run on a laptop), and the main findings | 0.75 |
| 2. Related Work | Open | nfl4th, and work on the uncertainty in fourth-down decisions; language models as decision makers, in sports and elsewhere; the decision models Nimble and Tev1. The bibliography below lists the sources | 0.5 |
| 3. Methodology | Joseph Catanzarite (draft 11 exists); Lu Zhu writes the part on System G | The plays, the systems, the repeated replies, the reliability test, the Holm adjustment and the count of repeated reasons | 1.25 |
| 4. Implementation and Deployment of the Pipeline | Louis Pierre | How the study's steps run as one pipeline, and how the team deploys it | 0.5 |
| 5. The JSON Case Format and System G | Lu Zhu | The JSON case format, and system G, which adds each action's expected points and two labels for the game situation: the need to take risk and the capacity to absorb it, each low, neutral or high | 0.5 |
| 6. Results | Lu Zhu (draft) | The main results table, the baselines, system G's three tables, the heuristic-rules trials' five questions, the paired comparisons, efficiency, and the checks of the models' written reasons, among them the count of repeated reasons | 2.0 |
| 7. Discussion | Joseph Catanzarite (offered on 22 November) | What the results mean for each hypothesis | 0.75 |
| 8. Limitations | Joseph Catanzarite (offered on 22 November) | What the study cannot show | 0.5 |
| 9. Next Steps | Ian, Lu, Louis, and Joseph | The work that follows this paper | 0.25 |
| 10. Appendices | Shared | The full tables and the proofs, in a separate supplementary document | Outside the 7 |
| References | Shared | The bibliography below, in AAAI's style | Up to 2 pages after the 7 |

The Methodology draft is longer than its budget, and Joseph Catanzarite leads its condensing.

## What each section rests on

1. **Methodology** covers the 100 close plays, the 100 clear plays and the 100 between plays of the 2026 season. It weights them to the real mix of 2026 plays. Each model answers every prompt three times. Most model+systems also answer with the actions in every order. A model+system, one model in one system, is reliable when it passes the reliability test after the Holm adjustment. Each claim has its own Holm count. The main results table has one, and so does each of system G's three questions. H2's paired comparisons, C minus B and D minus B, share one. H1's ten equivalence tests, each model in system C against Claude Opus 5.5 in system E, share one too. Each of the heuristic-rules trials' five questions has its own Holm count of ten, one test for each model. The paper states the broad idea that extra information helps only as a conclusion, with no p-value of its own. A benchmark, such as System H or expected points alone, tests no hypothesis. So it gets no verdict, no test and no place in a count, and its figure appears for reference.
   - **The count of repeated reasons** asks whether a model's reason is about the play in front of it. A reason that appears word for word on different plays cannot be about any one play. The count covers each model's valid replies in every system, with the actions in the usual order. A reply counts when its reason also appears on another play; the same reason on two runs of one play does not count. A second count replaces every number first, so it also catches a template reused with new numbers. The count leaves out the three retired models.
2. **The JSON Case Format and System G** is Lu Zhu's section. A labels proposal for the paper is pending acceptance by the team; Joseph Catanzarite posted it on Teams on 22 November. It numbers the prompts, not the systems: "prompt 1" to "prompt 6", with a column headed "Extra information in the prompt". Prompt 1 covers systems B and E; 2, C and F; 3, D; 4, G; 5, B+H; and 6, C+H. The model's name says whether it is small or large. The benchmarks get names instead: nfl4th's best action, the heuristic-rules benchmark, expected points alone and the trees. Once the team accepts it, the paper uses only the new labels and does not mention the letters. Until then, the paper's sections use the study's letters, A to H, B+H and C+H.
3. **Results** opens with the main results table, the reliability test that counts. It holds 34 tests, one for each model+system. System H, the program that follows six written heuristic rules, sits beside them for reference, with no test. After the Holm adjustment, 21 model+systems are reliable.
   - **H1:** Gemma 4 26B A4B gives up 0.22 points in system C. Claude Opus 5.5 gives up 0.16 in system E, and GPT-5.6 Sol 0.25. The equivalence test asks whether a small model in C comes within 0.25 points per play of Claude Opus 5.5 in E. Only Gemma 4 26B A4B does, after the Holm adjustment: it gives up 0.06 more points per play (95% range 0.01 to 0.13). The other nine give up 0.28 to 0.86 more.
   - **H2:** with the game situation alone (system B), no small model without reasoning is reliable. With the success probabilities added (system C), Gemma 3 4B and Ministral 8B are reliable. The paired comparisons test H2 directly, in one Holm count of 20. Seven of the 10 models give up less win probability in system C than in system B, beyond luck (an adjusted p-value under 0.05). Eight models give up less in system D than in B, and two (Gemma 3 4B and Llama 3.1 8B) give up more, beyond luck. Gemma 3 4B passes in C but not in B, yet its own difference, −0.15 (−0.29 to −0.02), is within luck.
   - **H3:** every run records tokens, cost and latency. Two figures plot quality against model size and against cost, for all twelve models. Over the calls behind the main results table, Gemma 4 26B A4B in system C costs $0.33 per 1,000 decisions. Claude Opus 5.5 in system E costs $7.11. Energy exists only for the Colab runs, read from the graphics card's own power counter. On the runs of 19 and 22 November, CodeCarbon's figure for the card agreed with that counter within 0.5%. In the run of 22 November, Qwen3.5-9B with its reasoning on used 499 joules above idle per valid reply. Qwen 2.5 7B used 15 joules in the same trials, but it wrote 63 tokens a reply, against 3,237. The runtime stopped once, so the 499 joules cover only the 238 calls after the restart. Those calls ran on an 80 GB card instead of the first session's 40 GB card.
   - **Baselines:** System A takes nfl4th's best action, so it gives up 0 by construction. System H and a trained model, gradient-boosted trees, use no language model. Both learned from nfl4th's choices, so they are benchmarks, not tests of the hypotheses. On the main results table's 300 plays, System H gives up 0.22 points (0.13 to 0.32). The trees give up 0.07 (0.04 to 0.11) with system B's inputs and 0.09 (0.05 to 0.14) with system C's.
   - **System G:** all ten models are reliable in G. After the Holm adjustment, G improves on system C for eight of them. Expected points alone is a benchmark, not a language model. On every play, it takes the action with the highest expected points and ignores the risk labels. Eight of the ten models in G give up more than expected points alone, and none gives up less.
   - **System H:** System H follows the six written heuristic rules and is a benchmark, not a language model. Two trials give ten models the same heuristic rules. One adds them to system B's prompt ("B plus the heuristic rules", B+H), the other to system C's ("C plus the heuristic rules", C+H). The plan of 17 November left out Qwen3.5-9B with its reasoning on, for time, and it answered on Colab on 22 November. So each question's Holm count holds ten tests, one for each model. Seven of the ten models are reliable in B+H, and nine in C+H. After the Holm adjustment, the heuristic rules improve on system B for eight models and on system C for five. They make Gemma 3 4B worse in both trials, and Ministral 8B worse in C. In B+H, four models give up at most 0.02 points per play more than System H, by their 95% ranges. They are Granite 4.2 8B, Gemma 4 26B A4B, Nemotron 3 Nano 30B A3B and Qwen3.5-9B with its reasoning on. The other six give up more, beyond luck, and no model gives up less beyond luck.
   - **The models' written reasons:** a judge model checks whether each reason argues for the model's own choice, and human labels check the judge. The count of repeated reasons takes one column in the table of checks on the reasons. It covers every system, G and the heuristic-rules trials included. Over all 300 plays, 844 of Qwen 2.5 7B's 5,399 valid replies (15.6%) repeat, word for word, a reason it gave on another play. With every number masked, its count rises to 1,113 (20.6%).
   - **Repeated reasons in the other models and systems:** Gemma 3 4B repeats 163 of 5,400 (3.0%), and Qwen3.5-9B with reasoning off 126 of 5,334 (2.4%). Gemma 4 26B A4B repeats 68 of 5,388 (1.3%), and the other eight models 9 or fewer. Counted one system at a time, Qwen 2.5 7B repeats most in system G: 276 of 899 replies (30.7%). With the numbers masked, Gemma 4 26B A4B repeats 227 of its 895 replies in B+H. In systems B, C, D and G it repeats 4 or fewer.
4. **Discussion** reads each hypothesis against the main results table, system G's three tables and the heuristic-rules trials' five questions. It also covers the order effect: some models lean toward the action listed first.
5. **Limitations** include these:
   - nfl4th is itself a model, with its own uncertainty.
   - Some choices of method came after the study knew the 200-play results, and the paper names each one.
   - Three models left the study: Llama 3.2 1B, Llama 3.2 3B and Command R7B.
   - The figures average valid replies only.
   - Qwen3.5-9B with its reasoning on answered B+H and C+H on Colab, but systems B and C through OpenRouter. The trials' comparisons with B and C go play by play, so part of its differences may come from the change of host.
6. **Next Steps** lists the structured-claims rerun, the change-the-situation test and weight-space programming. It adds training on text and a wider survey of decision models. It also adds a run on a MacBook, with CodeCarbon measuring its energy.
7. **Appendices** go in a separate supplementary document, as AAAI asks. They explain how the study chose the plays and why three models left. They also hold the Bonferroni and Holm adjustments and System H's six heuristic rules. The full tables of repeated reasons go there too. They give each model's two counts, on the 100 between plays and on all 300 plays. They also give its count in each system.

## Bibliography (draft)

Each entry matched its record at a publisher or registry on 20 November 2026: Crossref, DataCite, CRAN, arXiv, Semantic Scholar or Hugging Face. Three entries are exceptions: Holm (1979), which JSTOR holds without a DOI, and the two web pages on decision models, read on 13 November. The note after each entry names the section that uses it. The style follows the methodology draft, and AAAI's style replaces it later.

### Fourth-down decisions and win probability

- Baldwin, B. (2026). *nfl4th: Functions to calculate optimal fourth down decisions in the National Football League* (Version 1.0.7) [R package]. CRAN. https://doi.org/10.32614/CRAN.package.nfl4th (Methodology: the reference action.)
- Brill, R. S., Yurko, R., & Wyner, A. J. (2025). Analytics, have some humility: A statistical view of fourth-down decision making. *The American Statistician, 79*(3), 393–409. https://doi.org/10.1080/00031305.2025.2475801 (Related Work; Methodology: the critical value.)
- Brill, R. S., Yurko, R., & Wyner, A. J. (2026). Exploring the difficulty of estimating win probability: A simulation study. *Journal of Quantitative Analysis in Sports, 22*(1), 105–115. https://doi.org/10.1515/jqas-2024-0130 (Limitations.)
- Carl, S., & Baldwin, B. (2026). *nflfastR: Functions to efficiently access NFL play by play data* (Version 6.0.0) [R package]. CRAN. https://doi.org/10.32614/CRAN.package.nflfastR (Methodology: the plays.)
- Carter, V., & Machol, R. E. (1971). Operations research on football. *Operations Research, 19*(2), 541–544. https://doi.org/10.1287/opre.19.2.541 (System G: expected points.)
- Lock, D., & Nettleton, D. (2014). Using random forests to estimate win probability before each play of an NFL game. *Journal of Quantitative Analysis in Sports, 10*(2). https://doi.org/10.1515/jqas-2013-0100 (Related Work.)
- Romer, D. (2006). Do firms maximize? Evidence from professional football. *Journal of Political Economy, 114*(2), 340–365. https://doi.org/10.1086/501171 (Introduction; Related Work.)
- Sandholtz, N., Wu, L., Puterman, M., & Chan, T. C. Y. (2024). Learning risk preferences in Markov decision processes: An application to the fourth down decision in the National Football League. *The Annals of Applied Statistics, 18*(4), 3205–3228. https://arxiv.org/abs/2309.00756 (System G: the risk labels; Related Work.)
- Yurko, R., Ventura, S., & Horowitz, M. (2019). nflWAR: A reproducible method for offensive player evaluation in football. *Journal of Quantitative Analysis in Sports, 15*(3), 163–183. https://doi.org/10.1515/jqas-2018-0010 (Methodology: the play-by-play data.)

### Language models in sports and as decision makers

- Bespoke Labs. (2026). *Bespoke-Nimble-9B* [Model card]. Hugging Face. https://huggingface.co/bespokelabs/Bespoke-Nimble-9B (Related Work: the decision models.)
- Cekinmez, J., Wu, A. J., Xia, H., Shim, K. A., et al. (2026). SportD: How do VLMs physically strategize? arXiv:2607.14616. https://arxiv.org/abs/2607.14616 (Related Work: soccer decisions scored against a value model, as this study scores against nfl4th.)
- Cherickal, T. (2026, October 23). 20 best open-source AI decision models you can run locally in 2026. *HackerNoon*. https://hackernoon.com/20-best-open-source-ai-decision-models-you-can-run-locally-in-2026 (Related Work: the decision models.)
- Hu, Y., Song, K., Cho, S., Wang, X., et al. (2024). Can large language models do analytical reasoning? arXiv:2403.04031. https://arxiv.org/abs/2403.04031 (Related Work: counting from NBA and NFL play-by-play.)
- Logeshwaran. (2026, September 30). *Ollama decision models: Nimble, Tev1 and Jev, explained* [Web page]. https://www.logeshwaran.org/2026/09/ollama-decision-models-nimble-tev1.html (Related Work: the decision models.)
- Together AI. (2026). *Tev1-4B-experimental* and *Tev1-0.8B-experimental* [Model cards]. Hugging Face. https://huggingface.co/togethercomputer/Tev1-4B-experimental (Related Work: the decision models.)
- Wang, T., Gao, C., Chen, K., Chen, D., et al. (2026). FM-Bench: A benchmark for long-horizon management with competing agents. arXiv:2608.18423. https://arxiv.org/abs/2608.18423 (Related Work: a language model managing a football club.)
- Xia, H., Yang, Z., Wang, Y., Tracy, R., et al. (2024). SportQA: A benchmark for sports understanding in large language models. arXiv:2402.15862. Published at NAACL. https://arxiv.org/abs/2402.15862 (Related Work.)
- Yang, Z., Xia, H., Li, J., Chen, Z., et al. (2024). Sports Intelligence: Assessing the sports understanding capabilities of language models through question answering from text to video. arXiv:2406.14877. https://arxiv.org/abs/2406.14877 (Related Work.)

### Prompting, decomposition and the written reasons

- Khot, T., Trivedi, H., Finlayson, M., Fu, Y., et al. (2022). Decomposed prompting: A modular approach for solving complex tasks. arXiv:2210.02406. Published at ICLR. https://arxiv.org/abs/2210.02406 (H2: decomposition.)
- Pezeshkpour, P., & Hruschka, E. (2023). Large language models sensitivity to the order of options in multiple-choice questions. arXiv:2308.11483. Published at NAACL. https://arxiv.org/abs/2308.11483 (Methodology: every order; Discussion: the order effect.)
- Turpin, M., Michael, J., Perez, E., & Bowman, S. R. (2023). Language models don't always say what they think: Unfaithful explanations in chain-of-thought prompting. arXiv:2305.04388. Published at NeurIPS. https://arxiv.org/abs/2305.04388 (Results: the written reasons.)
- Wei, J., Wang, X., Schuurmans, D., Bosma, M., et al. (2022). Chain-of-thought prompting elicits reasoning in large language models. arXiv:2201.11903. Published at NeurIPS. https://arxiv.org/abs/2201.11903 (Methodology: the reasoning models.)
- Zheng, C., Zhou, H., Meng, F., Zhou, J., et al. (2023). Large language models are not robust multiple choice selectors. arXiv:2309.03882. Published at ICLR. https://arxiv.org/abs/2309.03882 (Methodology: every order; Discussion: the order effect.)
- Zheng, L., Chiang, W.-L., Sheng, Y., Zhuang, S., et al. (2023). Judging LLM-as-a-judge with MT-Bench and Chatbot Arena. arXiv:2306.05685. Published at NeurIPS. https://arxiv.org/abs/2306.05685 (Results: the judge of the reasons.)
- Zhou, D., Schärli, N., Hou, L., Wei, J., et al. (2022). Least-to-most prompting enables complex reasoning in large language models. arXiv:2205.10625. Published at ICLR. https://arxiv.org/abs/2205.10625 (H2: decomposition.)

### Small models, serving and energy

- Courty, B., Schmidt, V., Goyal-Kamal, Coutarel, M., Feld, B., Lecourt, J., et al. (2024). *mlco2/codecarbon: v2.4.1* [Software]. Zenodo. https://doi.org/10.5281/zenodo.11171501 (H3: energy.)
- Kwon, W., Li, Z., Zhuang, S., Sheng, Y., Zheng, L., Yu, C. H., et al. (2023). Efficient memory management for large language model serving with PagedAttention. In *Proceedings of the 29th Symposium on Operating Systems Principles* (pp. 611–626). https://doi.org/10.1145/3600006.3613165 (Methodology: the Colab runs.)
- Luccioni, S., Jernite, Y., & Strubell, E. (2024). Power hungry processing: Watts driving the cost of AI deployment? In *The 2024 ACM Conference on Fairness, Accountability, and Transparency* (pp. 85–99). https://doi.org/10.1145/3630106.3658542 (H3: energy.)
- Nguyen, C. V., Shen, X., Aponte, R., Xia, Y., et al. (2024). A survey of small language models. arXiv:2410.20011. https://arxiv.org/abs/2410.20011 (Introduction.)
- Samsi, S., Zhao, D., McDonald, J., Li, B., et al. (2023). From words to watts: Benchmarking the energy costs of large language model inference. arXiv:2310.03003. Published at the IEEE High Performance Extreme Computing Conference. https://arxiv.org/abs/2310.03003 (H3: energy.)

### Statistical methods

- Efron, B. (1979). Bootstrap methods: Another look at the jackknife. *The Annals of Statistics, 7*(1), 1–26. https://doi.org/10.1214/aos/1176344552 (Methodology: the 95% range.)
- Field, C. A., & Welsh, A. H. (2007). Bootstrapping clustered data. *Journal of the Royal Statistical Society: Series B, 69*(3), 369–390. https://doi.org/10.1111/j.1467-9868.2007.00593.x (Methodology: redrawing whole games.)
- Holm, S. (1979). A simple sequentially rejective multiple test procedure. *Scandinavian Journal of Statistics, 6*(2), 65–70. https://www.jstor.org/stable/4615733 (Methodology: the Holm adjustment.)
- Rubin, M. (2021). When to adjust alpha during multiple testing: A consideration of disjunction, conjunction, and individual testing. *Synthese, 199*, 10969–11000. https://doi.org/10.1007/s11229-021-03276-4 (Methodology: one Holm count per claim.)
- Schuirmann, D. J. (1987). A comparison of the two one-sided tests procedure and the power approach for assessing the equivalence of average bioavailability. *Journal of Pharmacokinetics and Biopharmaceutics, 15*(6), 657–680. https://doi.org/10.1007/BF01068419 (Methodology: H1's equivalence test.)

### The models

- Gemma Team. (2025). Gemma 3 technical report. arXiv:2503.19786. https://arxiv.org/abs/2503.19786 (Gemma 3 4B.)
- Google. (2026). *gemma-4-26B-A4B-it* [Model card]. Hugging Face. https://huggingface.co/google/gemma-4-26B-A4B-it (Gemma 4 26B A4B.)
- Grattafiori, A., Dubey, A., Jauhri, A., Pandey, A., et al. (2024). The Llama 3 herd of models. arXiv:2407.21783. https://arxiv.org/abs/2407.21783 (Llama 3.1 8B.)
- IBM. (2026). *granite-4.2-8b* [Model card]. Hugging Face. https://huggingface.co/ibm-granite/granite-4.2-8b (Granite 4.2 8B.)
- Mistral AI. (2025). *Ministral-3-8B-Instruct-2512* [Model card]. Hugging Face. https://huggingface.co/mistralai/Ministral-3-8B-Instruct-2512 (Ministral 8B.)
- NVIDIA. (2025). *NVIDIA-Nemotron-3-Nano-30B-A3B-BF16* [Model card]. Hugging Face. https://huggingface.co/nvidia/NVIDIA-Nemotron-3-Nano-30B-A3B-BF16 (Nemotron 3 Nano 30B A3B.)
- OpenAI. (2025). gpt-oss-120b & gpt-oss-20b model card. arXiv:2508.10925. https://arxiv.org/abs/2508.10925 (gpt-oss-20b.)
- Qwen Team. (2024). Qwen2.5 technical report. arXiv:2412.15115. https://arxiv.org/abs/2412.15115 (Qwen 2.5 7B.)
- Qwen Team. (2026). *Qwen3.5-9B* [Model card]. Hugging Face. https://huggingface.co/Qwen/Qwen3.5-9B (Qwen3.5-9B.)
- [CITATION NEEDED: Anthropic's model card or system card for Claude Opus 5.5.]
- [CITATION NEEDED: OpenAI's model card or system card for GPT-5.6 Sol.]

## Still to do

1. Fill the bibliography's two gaps, the model cards of Claude Opus 5.5 and GPT-5.6 Sol.
2. Cite the software versions the study ran. The entries above give nflfastR's current version and the CodeCarbon version that its archive record names. Confirm too that the Ministral 3 8B card describes the model OpenRouter served as Ministral 8B.
3. Read a sample of the repeated reasons in system G and in B+H. Results can then say whether those reasons quote the heuristic rules or ignore the play.
