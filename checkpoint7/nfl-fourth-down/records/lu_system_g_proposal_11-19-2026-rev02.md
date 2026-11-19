# Lu Zhu's proposal of 11 November 2026: system G, expected points, token tracking

Email from Lu Zhu to Ian, Louis and Joseph, 11 November 2026 (sent 1:47 AM local time), subject "Re: National Football League (NFL) fourth-down decisions". Lu's email, below the line, is copied word for word; only the mail client's AI overview is left out.

**Joseph's ruling (11 November 2026):** system G and the expected points are Lu's to implement. Her last section, token usage and computational cost tracking, falls to Joseph's side of the study (the runner and the scores).

---

Hi Ian, Joseph, and Louis,

I think we can add a rule-based risk assessment as an engineering feature to our input test cases to decompose the decision-making workflow and test our hypothesis.
Joseph has made a very detailed, structured test plan. Here I just want to highlight what I proposed to add.

**Experimental Design**

We propose six model configurations:

| System | Model | Input | Purpose |
|---|---|---|---|
| B | Small open LLM | Game state only | Small-model baseline |
| C | Small open LLM | Game state + success probabilities and potentially action-specific expected points | Quantitative decomposition |
| D | Small open LLM | Game state + full action WP | Full-information control |
| E | Large proprietary LLM | Game state only | Large-model baseline |
| F | Large proprietary LLM | Same quantitative components as C | Equivalent decomposition comparison |
| G (proposed) | Small open LLM | Same inputs as C + engineered risk assessment | Test human-engineered decomposition |

**Quantitative Components and Expected Points**

The nfl4th dataset provides success probabilities, including fourth-down conversion probability and field-goal success probability.
I also propose incorporating expected points (EP) to represent the potential reward and consequences associated with each action.
The nflfastR dataset contains expected-points estimates and can be linked to nfl4th plays using game and play identifiers, where available.
However, nflfastR's standard EP field describes the current game state, rather than directly providing separate expected-points estimates for every alternative action. I will investigate whether action-specific expected points can be calculated from the available success probabilities and estimated post-action outcomes.
This would provide two complementary quantitative features:
Success probability: Likelihood of successfully executing an action.
Action-specific expected points: Probability-weighted expected reward, including potential failure consequences.
The exact EP calculation procedure remains to be finalized. If action-specific EP estimates are not available in time for the pilot, we will proceed using the verified component probabilities.

**Proposed Risk-Assessment Decomposition (System G)**

I propose developing a deterministic, rule-based Python module that performs two classification tasks.

A. Action Risk and Reward Assessment
Using success probabilities and, where available, action-specific expected points, classify each available action as:
Risk: High / Medium / Low
Reward: High / Medium / Low
The classifications should consider the likelihood of failure, consequences of failure, and potential reward.

B. Game-State Risk Assessment
Classify the need for risk-taking based on the game situation, including:
Time remaining
Score differential
Field position
Yards to go
For example, a team trailing late in the game may have a greater need to take risks than a team protecting a substantial lead.

System G will receive these classifications alongside the same numerical information provided to System C.
The classification rules and thresholds are not yet finalized. They will be defined, tested on development cases, documented, and fixed before final evaluation.
Our goal is to determine whether deterministic, domain-specific feature engineering helps smaller LLMs interpret quantitative information more effectively.

**Evaluation Method**

We recognize that nfl4th predictions are statistical estimates and may not represent objectively optimal real-world decisions. However, within our controlled experiment, the highest-WP action serves as the operational ground-truth label defined by the reference model.
Our evaluation therefore measures agreement with the nfl4th reference policy, rather than proving objectively optimal football decisions.
The primary architectural contribution will be evaluated through G vs. C, which isolates the additional benefit of engineered risk assessment.

**Token Usage and Computational Cost Tracking**

Currently, we use monetary API cost as a usage metric. However, token pricing varies significantly among providers, making dollar cost alone insufficient for comparing computational usage.
I propose using separate API keys for different models and experimental configurations, where supported, to make usage tracking clear.
We should also record the input and output token counts returned by each API request.
Token usage is more independent of provider pricing than dollar cost, although different model tokenizers mean token counts are not perfectly equivalent measures of computational work.
Therefore, I suggest reporting both token consumption and monetary cost, with tokens serving as an additional usage indicator rather than replacing cost measurements.
We still need to find reliable metrics to report end-to-end latency.

------
Please let me know your thoughts on this experiment plan. I can start working on the engineering features if the team approves the plan.

Best regards,

Lu
