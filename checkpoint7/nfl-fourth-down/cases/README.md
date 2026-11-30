# The 50 NFL fourth-down cases

This folder holds the cases for the NFL fourth-down trial and the script that builds them. The scope is in `../scope_nfl_fourth_down_2026-11-07-rev35.md`. The prompt wording comes from `../football_prompt_draft_2026-11-07.txt`.

## What the files are

| File | What it is |
|---|---|
| `cases.json` | What the runner reads. Each case has an ID, its list of actions and three prompts: `none`, `components` and `full`. |
| `key.json` | The answer key and the provenance of each case: game, play, best action, probabilities of winning, the coach's real choice and the recomputed numbers. The models never see it. |
| `chosen_cases.md`, `chosen_cases.html` | The table for reviewing the cases: a legend, then one row per case. The Markdown is built by `build_cases.py`. Build the HTML with `../make_report_html.sh chosen_cases.md chosen_cases.html --wide`. |
| `build_cases.py` | Builds the three files above. |
| `components.R` | Runs the reference model, nfl4th, in R. |
| `components_2026.csv`, `components_2026.meta.json` | The results of `components.R` for every 2026 fourth down, frozen, with the R and package versions. |

The runner must send only `prompts[condition]` to a model. The prompts hold no team name, date or game identifier. The case IDs (`c01` to `c50`) are in random order, so an ID does not reveal whether a play is close or clear.

## How we chose the plays

1. The frame holds 1,004 plays from the 2026 season, in games not nearly decided. A play is close when its two best actions differ by less than 2 percentage points. It is clear when they differ by 5 or more. The published estimates file sets these labels.
2. A play is eligible only if the published file and the recomputed results agree on three things. They must offer the same actions. They must name the same best action. They must both call the play close, or both call it clear. In all, 921 of the 1,004 plays pass.
3. The builder takes 13 close and 12 clear plays with two actions. It takes 12 close and 13 clear plays with three. That gives 25 close plays, 25 clear plays and 25 plays with two actions.
4. In each group the builder keeps the plays with the smallest hash. A hash is a long number that a fixed recipe, SHA-256 (Secure Hash Algorithm, 256 bits), computes from the text `seed|group|game_id|play_id`. The selection seed is 20261108. It has nothing to do with a model's seed.

### Why the eligibility rule exists

The Components prompt needs two numbers that only nfl4th computes. They are the chance of making the first down and the chance that the field goal is good. The published file does not hold them, so we ran nfl4th 1.0.7 on every 2026 fourth down.

That run does not reproduce the published file exactly. We compared the two on 1,847 plays and ignored the sign of each difference. The field goal's probability of winning differs by 0.24 percentage points on average and by 4.0 at most. The try for a first down differs by 0.03 and the punt by 0.04 on average. The best action differs on 56 plays. We do not know the cause, and the published file may come from a different package version.

The answer key and the Full prompt use the published numbers. Components uses the recomputed ones. The eligibility rule keeps out of the trial any play where the two sources would give different answers. Among the 50 chosen plays the largest difference between the sources is 1.78 percentage points.

## How to rebuild

1. Set the data folder: `export NFL_DATA=~/data/thea-nfl`. It must hold the frozen copies of `nfl4th/pre_computed_go_boost.rds` and `nfl4th/pbp_all/play_by_play_2026.parquet`. The file `../scripts/README.md` says where to download them. A newer download can differ from the frozen copy, so check the SHA-256 values in `key.json`.
2. Build the cases:

   ```bash
   uvx --with pandas --with numpy --with pyarrow --with pyreadr python -I build_cases.py --out .
   ```

   Two runs give byte-identical files. To build three plays only, add `--test3` and give another folder to `--out`. The script refuses `--test3` with `--out .`, because that would overwrite the 50 cases.

   The other two sets come from the same script. `--plays 200 --out ../cases_200` builds the 200 plays. `--plays between --out ../cases_between` builds the 100 between plays: their gap is 2 points or more but under 5, which the 50 and the 200 leave out. They split into 50 plays with two actions and 50 with three, and their IDs run from b01 to b100. Then `python3 ../position/make_reordered.py --source ../cases_between/cases.json --out-dir ../cases_between --reverse-two-action-only` writes their actions in every other order the balanced figures need.

   `--plays extra --out ../cases_extra` builds the 149 plays that bring the study to 449 (study log entry 78). Then run these three commands from this folder, in this order. The second needs the pinned packages of Lu Zhu's expected-points program:

   ```bash
   python3 ../position/make_reordered.py --source ../cases_extra/cases.json --out-dir ../cases_extra --reverse-two-action-only
   uvx --with-requirements ../../../checkpoint8/risk_assessment/action_risk/requirements-ep-prototype.txt python ../system_g/build_g_inputs.py --rebuild-extra
   python3 ../rules_page/build_heuristics_prompts.py
   ```
3. To recompute `components_2026.csv`, replace `--out .` with `--refresh-components`. This needs R 4.3.3 with nfl4th 1.0.7 in `~/R/library`. It also needs the internet, because the package reads the schedule from the nflverse site. Later runs can differ if nflverse changes the schedule. So the frozen file is the input of record.

`key.json` records the SHA-256 of the three input files and of the prompt draft. If one of them changes, the hash shows it.

## Open items

- The format of the case file for the final study depends on Lu's answer. The trial does not wait for it.
- A penalty cancelled four of the chosen real plays (c22, c37, c40 and c50). The key records the coach's choice as `no_play` for them, although the play description shows a kick for c40 and c50. The scores do not use the coach's choice.
