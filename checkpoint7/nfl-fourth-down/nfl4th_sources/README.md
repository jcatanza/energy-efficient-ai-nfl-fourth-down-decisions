# nfl4th files behind the answer key and the success chances

nfl4th, the reference model, comes in two versions, and the study uses one fixed file from each. Nothing in the study should fetch the copy that is current on the day the code runs. Joseph Catanzarite ruled this on 1 December 2026: use the release, and compare it only with one development-version file kept in this folder. All dates and times here are UTC.

## The files

| File | What it is | Source | sha256 |
|---|---|---|---|
| `pre_computed_go_boost_downloaded_2026-11-08.rds` | nfl4th's published chances to win per action (2014 to 2026). The answer key comes from it. | Downloaded on 8 November 2026 at 01:10 from `https://github.com/nflverse/nfl4th/releases/download/nfl4th_infrastructure/pre_computed_go_boost.rds` | `4a02935d3858ba33cb11667e9e53dee1c3a3a010dc41396f9a04c4d46dbe6c0f` |
| `fd_model_1.0.7.rds` | The yards-gained model that release 1.0.7 downloads when it runs | `https://github.com/nflverse/nfl4th/releases/download/model_archive/fd_model.rds`, downloaded on 8 November 2026 at 02:45 | `db1c1763e763df41e11e013088d77889ddf57f75025e8529e1f587e0c2c4c31a` |
| `wp_model_1.0.7.rds` | nfl4th's own win-probability model, which release 1.0.7 downloads when it runs | `https://github.com/nflverse/nfl4th/releases/download/model_archive/wp_model.rds`, downloaded on 8 November 2026 at 02:45 | `80adad2eb8d5cfb1e9610a31e7b123f9d88f73ce6706fba1ebf9da1b1cc54483` |

The case files record the first checksum as `estimates_sha256`, so they show which copy built them. The folder stands alone, so it keeps its own copy of the yards-gained model even though Lu Zhu's folder holds an identical one.

## Using the published file

The case builder, `cases/build_cases.py`, reads `pre_computed_go_boost.rds` from the folder that `NFL_DATA` names. To rebuild the cases from this copy, copy it into that folder under that name. Then check that its sha256 matches `estimates_sha256` in the case files.

## Which version made each file

- **Release 1.0.7** (tag `v1.0.7`, 2 March 2026), on CRAN (the Comprehensive R Archive Network). We ran it with R 4.3.3 to get the chance of a first down and of a good field goal (`cases/components_2026.csv`). The R library held nflfastR 6.0.0, nflreadr 1.5.1 and xgboost 3.2.1.1, all installed on 8 November 2026 and unchanged since. At run time, nfl4th 1.0.7 downloads the two model files above. The authors could replace those downloads, so the copies here are the ones our run used.
- **Development version 1.0.7.9001** (commit `2ac170b`, 22 October 2026). In it, the nfl4th authors fixed the punt model's return-touchdown and block rates (pull request #61, 21 October). The same change started the receiving team at its own 30 after a kickoff, not its own 25, from 2024 on, to match the NFL's kickoff rules. They also changed the field goal model (#63, 22 October). Their daily workflow, `update_precompute.yaml`, rebuilt the published 2026 figures with this code on 7 November 2026 at 15:56, before our download. The next build started on 8 November at 16:23, after it. That workflow rebuilds only the current season, so the published 2025 figures still match release 1.0.7 exactly.
- The development version changed again on 16 November 2026 (#64, version 1.0.7.9002), so today's published file differs from the copy here.

## Other copies in the repository

- `checkpoint8/risk_assessment/action_risk/source_data/pre_computed_go_boost.rds` (Lu Zhu's, sha256 `2b1ab98f...`) is a later download. On every play that both copies hold, its chances to win are identical to ours. It has 221 more 2026 plays, from 14 week-9 games played after our download. Lu's expected-points program does not read it.
- `checkpoint8/risk_assessment/action_risk/source_data/fd_model.rds` is identical to `fd_model_1.0.7.rds`.
- `checkpoint8/risk_assessment/action_risk/source_data/punt_data.rds`, which Condition C's expected points use, is nfl4th's punt table at commit `303ce9d` (21 October 2026, development version 1.0.7.9001). It is not the release's table: it has 5,695 rows, against 5,483 in release 1.0.7.

## Not kept here

- Release 1.0.7 also downloads a games file, `games_nfl4th.rds`, which holds the pre-game betting lines. nfl4th refreshed it on this machine after our run, so the copy our run used is gone.
- Our 2026 play-by-play file, `play_by_play_2026.parquet` (9.1 MB, saved on 8 November 2026 at 02:55, sha256 `5568fde49a71aeed1859e8954ce4327195ef76fa61f38b4eadc6a758db09cc99`), stays in `NFL_DATA`.
