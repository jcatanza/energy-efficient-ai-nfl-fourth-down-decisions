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

## Running the tests

The tests read the saved replies, so they call no language model. From the repository's root folder:

```bash
uvx --with-requirements tests/requirements.txt --with markdown python -m unittest discover -s tests
```

One test rebuilds the 2026 plays from the NFL play-by-play data. It needs the setting `NFL_DATA` to name a folder that holds those data, and it skips without it.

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
