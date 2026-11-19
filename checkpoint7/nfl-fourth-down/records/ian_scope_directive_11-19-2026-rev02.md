# Ian's scope directive for the NFL fourth-down study, 9 November 2026

Ian McCulloh's email of 9 November 2026, sent at 4:58 AM to Joseph Catanzarite, Lu Zhu and Louis Pierre. Ian's text below is copied word for word; only the mail client's summary line above it is left out.

---

Ian McCulloh
Mon, Nov 9, 4:58 AM
to me, Lu, Louis, Joseph

Team,

I have reviewed the proposal to move our research from petroleum engineering to NFL fourth-down decisions, along with the relevant scientific literature. I like the change in domain, with some important changes to the experimental design and the scientific claims we intend to evaluate.

Overall Assessment

The most promising scientific contribution is not simply demonstrating that small language models can reproduce the recommendations of an existing deterministic model. It is investigating whether a deliberately engineered system of smaller, fit-for-purpose AI models and quantitative tools can provide decision support comparable to or better than a large, monolithic foundation model—while requiring fewer computational resources and remaining independently deployable.

This is the central proposition I want our research to address.

The scientific literature has already established that language models can benefit from specialized computational tools and that combining models and tools can improve performance and reduce costs. Therefore, demonstrating that an LLM performs better when provided with quantitative calculations is not, by itself, a sufficiently novel contribution.

Our opportunity is to investigate whether decomposition reduces the model capacity and computational resources required to achieve a specified level of decision quality.

I am particularly interested in demonstrating an alternative to proprietary foundation-model platforms. I envision an AI ecosystem in which researchers, businesses, and individuals can develop, distribute, and deploy smaller specialized models without depending entirely on a few large technology companies.

However, this is our motivation, not a conclusion we should assume. The experiments must demonstrate the benefits objectively.

1. Scientific Hypotheses

Please organize the experiments and conference paper around the following three hypotheses.

H1 — Small-Model Sufficiency

For a bounded, domain-specific decision problem, a smaller, fit-for-purpose language model can achieve decision quality comparable to a much larger proprietary foundation model.

We must directly compare smaller models with at least one representative large model, such as Claude or ChatGPT, under equivalent conditions.

H2 — Decomposition Improves Performance

Decomposing a complex decision into specialized quantitative calculations and language-model reasoning improves decision quality compared with requiring an LLM to solve the entire problem.

We also want to determine whether decomposition reduces the minimum model size necessary to achieve an acceptable level of performance.

This is our primary architectural hypothesis.

H3 — Modular Systems Improve Computational Efficiency

A modular system using smaller, specialized models and deterministic components can achieve comparable or better decision quality with lower total computational requirements than a large proprietary LLM.

We must measure this rather than assume that fewer parameters automatically mean lower cost or energy consumption.

These hypotheses are related but distinct. An improvement in decision quality does not automatically demonstrate greater efficiency, and a reduction in computational cost does not necessarily demonstrate comparable decision quality.

2. Required Experimental Comparisons

I want the revised design to include the following systems.

System

Configuration

Research purpose

A

nfl4th deterministic reference model

Establish the quantitative baseline

B

Small LLM, game state only

Measure standalone small-model performance

C

Small LLM + nfl4th component probabilities

Test the benefit of decomposition

D

Small LLM + full nfl4th action probabilities

Test whether the model correctly interprets numerical recommendations

E

Large proprietary LLM, game state only

Establish the monolithic-model baseline

F

Large proprietary LLM + component probabilities

Compare small and large models under equivalent decomposition conditions

The large proprietary LLM benchmark is required, not optional. Without it, we cannot substantiate our claim that smaller, fit-for-purpose models provide an effective alternative.

Please select and document the specific Claude or OpenAI model version, inference configuration, and pricing.

The initial experiment should retain the None, Components, and Full conditions described in the current scope. The primary comparison is None versus Components. Full is a useful control but does not independently establish decision-making capability because the reference probabilities effectively reveal the preferred action.

3. Clarify the Role of the Deterministic Model

This is a critical point.

The current scope uses nfl4th to calculate the estimated win probability of each action and then evaluates whether the LLM selects the action with the highest estimated probability.

That is useful for measuring agreement with a reference decision policy, but it does not prove that the LLM makes objectively better decisions.

Furthermore, if nfl4th already calculates the win probability of every available action, a simple deterministic rule can select the preferred action without an LLM.

We must therefore distinguish between reproducing the reference model's recommendations and demonstrating superior real-world decision quality.

For the primary experiment, nfl4th will serve as the quantitative reference. The performance metrics will measure how closely each LLM system approximates that reference.

Please include the deterministic selection rule explicitly as a baseline. It will achieve zero deficit against its own reference probabilities by construction, and that result should be reported transparently.

The paper must explain why using an LLM might nevertheless be valuable—for example, when the system needs to interpret less structured information, integrate additional context, or operate in domains where a complete quantitative decision model is unavailable.

We should not claim that these capabilities have been demonstrated unless they are actually evaluated.

The recent NFL literature also makes clear that nfl4th should not be treated as perfect ground truth. Its outputs are estimates, and the underlying statistical models may omit important factors.

Accordingly, describe the main outcome as agreement with a reproducible quantitative reference policy, not proof of objectively optimal football decisions.

4. Required Performance and Efficiency Metrics

The scientific contribution must examine both decision quality and the resources required to achieve that quality.

Please capture the following measurements for each system.

Category

Required measurement

Decision quality

Agreement with nfl4th, mean win probability deficit, and performance on close versus clear decisions

Statistical reliability

Confidence intervals, paired comparisons, and variability across runs

Model capacity

Parameter count, architecture, quantization, and model version where available

Token efficiency

Input tokens, output tokens, and total tokens per decision

Inference cost

Actual or estimated API cost per decision

Latency

End-to-end decision time and, where possible, model inference time

Hardware

GPU type, memory requirements, and deployment configuration

Energy

Measured energy per decision if instrumentation and hardware permit

Deployability

Open-weight availability, licensing, and ability to operate without a proprietary API

Token consumption, cost, and latency are required metrics.

I would also like energy consumption measured where feasible, particularly for smaller models running locally or on Colab. If reliable power measurement is unavailable, report hardware and runtime information rather than inventing energy estimates.

For modular systems, include the computational cost and latency of the quantitative components. We must compare complete systems, not just the LLM inference portion.

Our most important result may be a quality-versus-resource-cost comparison demonstrating how much model capacity and computational expense can be avoided through decomposition.

I would particularly like to see a figure showing decision quality versus model size and a second figure showing decision quality versus inference cost.

5. Statistical Design and Reproducibility

The proposed 50-case experiment is a reasonable pilot, but it should not be treated as sufficient evidence for broad conclusions without assessing statistical power.

Please:

Use identical game situations across the model and decomposition conditions.
Retain the distinction between close and clear fourth-down decisions.
Report paired comparisons and confidence intervals.
Account for the fact that repeated model runs on the same game situation are not independent cases.
Expand the sample if the pilot indicates that more observations are necessary and time permits.
Preserve model versions, prompts, datasets, inference settings, scoring procedures, and experimental code.
Avoid evaluating decisions using information that became available only after the play occurred.
The 2026 plays are useful because they reduce the likelihood that the models encountered those specific situations during training. However, confirm model release dates and do not assume that availability after a particular date automatically proves the absence of training-data contamination.

Please also define an acceptable performance threshold before examining the final results. This will allow us to evaluate the minimum model size needed to meet a predetermined decision-quality standard rather than selecting a threshold retrospectively.

6. What Would Constitute a Novel Scientific Finding?

I do not believe the contribution should be framed simply as showing that a small LLM can make NFL fourth-down decisions.

The strongest possible findings would be:

Finding A: A smaller LLM with specialized computational components achieves decision quality comparable to a large proprietary LLM without those components.

Finding B: Decomposition measurably reduces the model size required to achieve a predefined performance threshold.

Finding C: A modular small-model architecture achieves a superior quality-cost tradeoff, measured through token consumption, inference cost, latency, and potentially energy consumption.

These findings would directly support the architectural proposition motivating our research.

We may not establish all three within the available time. However, the paper must clearly distinguish supported findings from hypotheses requiring further investigation.

An unsuccessful hypothesis is not an unsuccessful scientific study. I want defensible results, not predetermined conclusions.

7. Relevant Scientific Literature

The following publications should inform the experimental design and appear in the paper's related-work section.

NFL decision modeling and uncertainty

Brill, Yurko, and Wyner (2025) examined uncertainty in NFL fourth-down recommendations. Their research demonstrates that the estimated optimal action can be subject to substantially more statistical uncertainty than is commonly acknowledged. This challenges the assumption that the highest estimated win probability always establishes the correct decision.

Brill, Yurko, and Wyner (2026) further demonstrated that dependence among football plays can create bias and variance in win-probability estimation and reduce effective sample size. Their findings reinforce the need to distinguish estimated decision quality from objective correctness.

Raymond and Manuel (2026) examined player-level factors and selection bias in NFL fourth-down decisions. Their findings indicate that coaches may use decision-relevant information absent from conventional datasets and that player characteristics affect conversion outcomes. This helps explain why a quantitative reference model is not necessarily a complete representation of the decision problem.

Modular AI and computational decomposition

Schick et al. (2023), Toolformer, demonstrated that language models can use external computational tools to improve performance.

Gao et al. (2023), Program-Aided Language Models, demonstrated that language models can delegate computational tasks to conventional programs rather than performing every reasoning step internally.

Chen, Zaharia, and Zou (2024), FrugalGPT, demonstrated that strategically combining language-model capabilities can substantially reduce inference costs while preserving or improving task performance.

Together, these publications establish the foundation for our work. Our contribution must go beyond demonstrating that tools help LLMs. We want to quantify the effect of decomposition on the minimum required model capacity and the overall quality-efficiency tradeoff.

8. Deadline and Deliverable

The November 26, 2026 deadline remains firm.

The deliverable is a complete, submission-ready scientific paper intended for a peer-reviewed conference, with experimental results—not merely a research proposal, demonstration, or technical progress report.

Please use the following schedule:

November 9–13: Experimental design and pilot

Finalize the hypotheses, large-model benchmark, deterministic baseline, model configurations, evaluation metrics, and revised experimental protocol. Execute the initial 50-case pilot.

November 14–19: Experiments

Complete the small-versus-large model comparisons, decomposition experiments, and computational measurements. Expand the evaluation sample as necessary and feasible.

November 20–23: Analysis and paper preparation

Complete the statistical analysis and construct the figures and tables. Draft the conference paper, including the literature review, methods, results, limitations, and implications.

November 24–25: Scientific review and revision

Critically evaluate whether the results support each hypothesis. Verify reproducibility, references, statistical claims, and resource measurements. Complete the submission-ready manuscript.

November 26: Final delivery

Deliver the completed conference paper and supporting experimental results.

Please identify an appropriate peer-reviewed conference and its submission requirements. The November 26 milestone is our internal manuscript deadline; actual submission and acceptance will depend on the selected venue's schedule and review process.

9. References (APA Format)

NFL decision modeling and uncertainty

Brill, R. S., Yurko, R., & Wyner, A. J. (2025). Analytics, have some humility: A statistical view of fourth-down decision making. The American Statistician, 79(3), 393–409. https://doi.org/10.1080/00031305.2025.2475801

Brill, R. S., Yurko, R., & Wyner, A. J. (2026). Exploring the difficulty of estimating win probability: A simulation study. Journal of Quantitative Analysis in Sports, 22(1), 105–115. https://doi.org/10.1515/jqas-2024-0130

Raymond, S., & Manuel, N. (2026). 4th downs decoded: A selection-bias-adjusted study of player impact on fourth down conversions in the NFL. Journal of Sports Economics. Advance online publication. https://doi.org/10.1177/15270025261490907

Modular AI and computational decomposition

Schick, T., Dwivedi-Yu, J., Dessì, R., Raileanu, R., Lomeli, M., Hambro, E., Zettlemoyer, L., Cancedda, N., & Scialom, T. (2023). Toolformer: Language models can teach themselves to use tools. Advances in Neural Information Processing Systems, 36. https://proceedings.neurips.cc/paper/2023/hash/d842425e4bf79ba039352da0f658a906-Abstract-Conference.html

Gao, L., Madaan, A., Zhou, S., Alon, U., Liu, P., Yang, Y., Callan, J., & Neubig, G. (2023). PAL: Program-aided language models. In Proceedings of the 40th International Conference on Machine Learning (Vol. 202, pp. 10764–10799). PMLR. https://proceedings.mlr.press/v202/gao23f.html

Chen, L., Zaharia, M., & Zou, J. (2024). FrugalGPT: How to use large language models while reducing cost and improving performance. Transactions on Machine Learning Research. https://mlanthology.org/tmlr/2024/chen2024tmlr-frugalgpt/

10. Final Direction

I support the NFL transition because it gives us a reproducible quantitative benchmark, a meaningful decision problem, and a practical opportunity to compare small models, large foundation models, and engineered hybrid architectures.

However, the ultimate research objective is broader than football analytics.

We want to determine whether human-engineered decomposition enables smaller, specialized AI models to deliver decision-support capabilities that would otherwise require much larger, more expensive, proprietary foundation models.

Our strongest contribution would be evidence that decomposition produces a measurable reduction in required model capacity or computational cost without sacrificing decision quality.

The deterministic model remains an essential baseline. We must acknowledge both its value and its limitations, while avoiding claims of superior real-world decision-making that our experiments cannot support.

Please revise the scope accordingly, prioritize the experiments that directly test these hypotheses, and maintain the November 26 deadline.

The scientific contribution should be about fit-for-purpose AI architecture, decision quality, and efficiency, using NFL fourth-down decisions as the experimental domain.

Kind Regards,

Ian
