# checkpoint8

This folder holds Lu Zhu's work for checkpoint 8 of the course project. It computes the expected points behind Condition C and holds her analyses and graphs of the study's runs. The rest of the study, including Joseph Catanzarite's code, is in `checkpoint7/nfl-fourth-down/`, because the study began during checkpoint 7. That folder's README maps its parts, and its `study_log.md` records every step and decision.

- `risk_assessment/` holds the code that computes each action's expected points, which Condition C adds to Condition B's prompt. It also computes two risk labels for the game state: the need to take risk and the capacity to absorb it. The old System G gave the models both labels; none of the paper's Conditions uses them. Its script `build_json_cases.py` writes the plays as JSON cases, without the answer key. Its own README describes the files.
- `test-results-and-graphs/` holds her analyses of the study's runs, with their graphs. They cover model performance, position bias, and the paired differences between each of Conditions B to E and Condition A, with their uncertainty. Figures 1 and 2 of the paper come from these analyses.

The paper names the five prompt Conditions A to E, and the repository's README maps them to the names in the code. Her programs label the same Conditions "Test A" to "Test E"; `test-results-and-graphs/scenario_labels.py` and the first table of `graphs.ipynb` define those labels. The study's older files use system letters, and the fields `legacy_system` and `legacy_scenario` of her tables keep them.
