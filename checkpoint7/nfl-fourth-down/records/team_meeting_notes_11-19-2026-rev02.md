# THEA team meeting, 11 November 2026: Joseph Catanzarite's notes

Joseph Catanzarite wrote these notes on the team meeting of 11 November 2026. They are copied word for word.

---

Notes on today's team meeting . Main discussion points (1) Ian reminded us about the goal: exploring performance of SLMs on this decision problem and seeing if we can get close to the performance of foundation LLMs with models that can fit on a MacBook. (2) Ian also wants to measure and compare the energy consumption of various models. (3) Lu's idea is to see if adding human engineered features  can help SLMs perform. I considered this and realize its a great idea, because SLMs sometimes dont understand how to compare numbers so they might not always realize that 74% success probability is better than 48% Lu's idea is to introduce a risk parameter for each possible action. By making risk a categorical parameter with values in {low, medium, high}, the SLMs might find it easier to make good deicisons. We can use the risk parameters with the game state, or with the game state and the success probabilities.  I noted that the success probabilities for both actions may already factor in risk probabilities. But then I noted that the categorical variable may be more useful to the SLM due to its limited understanding of arithmetic. It will be very interesting to see if this will make a difference.
