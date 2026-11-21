# checkpoint8

This folder is not the branch of the same name. The branch `checkpoint8` is the whole repository as it stands now, with every folder in it, and every commit goes there. This folder is one place inside that branch, and it holds only Lu Zhu's new work for checkpoint 8.

- `risk_assessment/` holds the code that builds Test C's inputs (checkpoint7 System G). They are each action's expected points and two labels for the game situation: the need to take risk and the capacity to absorb it. Its script `build_json_cases.py` writes the plays as JSON cases, without the answer key. Its own README describes the files.
- `test-results-and-graphs/` holds her analyses of the study's runs, with their graphs. They cover model performance, position bias, and the paired differences between Tests B–E and reference Test A with their uncertainty.

The rest of the study, including Joseph Catanzarite's code, lives in the folder `checkpoint7/nfl-fourth-down/`, because the study began during checkpoint 7. That folder's README maps its parts, and its `study_log.md` records every step and decision.

Current checkpoint8 report labels are defined in `test-results-and-graphs/scenario_labels.py` and the scenario table at the beginning of `graphs.ipynb`. Checkpoint7 retains its original labels; `legacy_*` fields preserve the correspondence.
