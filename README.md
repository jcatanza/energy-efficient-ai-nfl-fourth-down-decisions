# Small language models and NFL fourth-down decisions

This repository holds the code, prompts, saved model replies and analyses of a study of fourth-down decisions in the National Football League (NFL). The study asks whether added information in the prompt lets a small language model decide as well as a large commercial model, for less money and energy. Ten small-model configurations and two large commercial models decided 449 plays from the 2026 season.

The workshop paper "Toward Energy-Efficient AI: Quantitative and Heuristic Prompt Augmentation as an Alternative to Language Model Scale" reports the results. It was written for the EMC2-12 workshop at AAAI-27.

The study's team is Joseph Catanzarite, Lu Zhu, Louis Pierre and Ian McCulloh, with Claude as research partner.

## Where to start

| Folder or file | What it holds |
|---|---|
| `checkpoint7/nfl-fourth-down/paper_emc2/SUPPLEMENT.md` | The workshop paper's supplement: each model's identifier, host and settings, and how the H1 limit was chosen |
| `checkpoint7/nfl-fourth-down/study_log.md` | The study's record: every decision, run and check, numbered and dated |
| `checkpoint7/nfl-fourth-down/paper_emc2/` | The programs that rebuild every number of the workshop paper; its README gives the order in which they run |
| `checkpoint7/nfl-fourth-down/paper/` | An index of every results table, document and figure, in the newest file whose name begins `results-tables-documents-and-figures-index` |
| `checkpoint7/nfl-fourth-down/results/` | The saved reply of every model call, and the scored results |
| `checkpoint8/` | Lu Zhu's expected-points and risk-assessment programs, analyses and figures |
| `checkpoint7/evaluation/` | Louis Pierre's evaluation checks, which put his framework document `checkpoint7/WORKFLOW_DECOMPOSITION_AND_VALIDATION.md` into practice |
| `tests/` | The tests |

## The names of the conditions

The paper names five prompt Conditions, A to E. The code and the study's older files use other names, and the older letters differ from the paper's: system B is Condition A, and system C is Condition B. Every prompt also gives the game state and lists the offered actions. The supplement holds the same table.

| The paper | Added to the game state | `condition` in the saved replies | Older name (study log, early files) | Lu Zhu's programs |
|---|---|---|---|---|
| Condition A | nothing | `none` | system B | Test A |
| Condition B | action-success probabilities | `components` | system C | Test B |
| Condition C | action-success probabilities and expected points | `risk_no_labels` | system G without labels | Test C |
| Condition D | heuristic rules | `heuristics_b` | system B+H | Test D |
| Condition E | action-success probabilities and heuristic rules | `heuristics_c` | system C+H | Test E |
| Condition A, large models | nothing | `none` | system E | Large Models Baseline 1 |
| Condition B, large models | action-success probabilities | `components` | system F | Large Models Baseline 2 |

## Running the tests

The tests read the saved replies, so they call no language model. From the repository's root folder:

```bash
uvx --with-requirements tests/requirements.txt --with markdown python -m unittest discover -s tests
```

One test rebuilds the 2026 plays from the NFL play-by-play data. It needs the setting `NFL_DATA` to name a folder that holds those data, and it skips without it.

## Reproducing the study

Rebuilding the paper's numbers needs no key and no model call. Sending the model calls again needs a key and money, and two configurations also need a rented graphics card.

1. **The numbers.** The programs in `checkpoint7/nfl-fourth-down/paper_emc2/` rebuild every number of the paper and its Figure 3 from the saved replies. Their README gives the order. One step rebuilds Lu Zhu's per-call table (148 MB), which the repository does not keep. Figures 1 and 2 come from Lu Zhu's notebook `checkpoint8/test-results-and-graphs/graphs.ipynb`; the README of `paper_emc2/` names its cells.
2. **The plays.** `checkpoint7/nfl-fourth-down/cases/build_cases.py` builds the 449 plays again from the 2026 play-by-play data, in the folder that the setting `NFL_DATA` names.
3. **The model calls.** `checkpoint7/nfl-fourth-down/run_trial.py` sent every OpenRouter call. It reads the key from the setting `OPENROUTER_API_KEY`, or from a JSON file with an `OPENROUTER_API_KEY` entry, named with `--key-file`. The calls cost money: `checkpoint7/nfl-fourth-down/results/emc2_cost_tokens_449.md` gives each model's cost per 1,000 calls. New replies will differ from the saved ones in detail, because the models sample their answers and the hosts can change.
4. **The Colab runs.** Qwen 2.5 7B and, in Conditions D and E, Qwen3.5-9B with reasoning on ran on rented Google Colab graphics cards. `checkpoint7/nfl-fourth-down/colab/` holds the notebooks and the programs that make them. A rerun needs Colab compute units.

## Data from other sources

- The 2026 NFL play-by-play data come from the nflverse project, under the Creative Commons Attribution 4.0 license (CC BY 4.0).
- The success chances, win probabilities and expected points come from the R packages nfl4th and nflfastR and the model package fastrmodels, under the MIT License. The files that the study pinned are in `checkpoint7/nfl-fourth-down/nfl4th_sources/` and `checkpoint8/risk_assessment/action_risk/source_data/`.

`THIRD_PARTY_NOTICES.md` lists each of these files with its source, license and copyright line.

## What this copy leaves out

The project began with decisions about oil-well workovers, before it turned to football in November 2026. That work stays in the team's private repository.

Its history keeps each commit of the team repository that changed these files, with its author and date. No past commit holds an oil-well file, and every past version of the notebook named below has the same edit. It holds 922 files copied from the private repository at commit 3b4b477. Every file is unchanged, byte for byte, except one: `checkpoint8/test-results-and-graphs/graphs.ipynb` printed two messages that named folders on its author's computer. In the copy, each file path in them starts at the repository's own folders.

The copy leaves out 546 files:

| What stays out | Files |
|---|---|
| Oil-well work | 475 |
| The team repository's own README, which this README replaces | 1 |
| Checkpoint 1, the HellaSwag benchmark | 29 |
| Tests of the oil-well work only | 31 |
| Scripts that read oil-well results | 3 |
| The programs that make this copy | 7 |

Some kept documents mention the oil-well work, because the football study's design came from it. No kept file holds oil-well data.

## License

The team's own code and documents are under the MIT License, in the file `LICENSE`.
