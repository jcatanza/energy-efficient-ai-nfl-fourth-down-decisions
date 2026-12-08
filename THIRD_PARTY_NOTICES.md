# Data and code from other sources

This repository includes files from four nflverse projects. The data and model files are unchanged as downloaded: the manifest `checkpoint8/risk_assessment/action_risk/source_data/manifest.json` records the source address and SHA-256 checksum of the five files in that folder, and `checkpoint7/nfl-fourth-down/nfl4th_sources/README.md` records those of the three files in its folder. The three R files in `code_snapshots/` are copies of upstream helper code; no checksum of them is recorded. The study's case files, such as those in `checkpoint7/nfl-fourth-down/cases_200/`, are built from these data.

## nflverse-data: the 2026 play-by-play data

- **File:** `checkpoint8/risk_assessment/action_risk/source_data/play_by_play_2026.parquet`
- **Source:** the nflverse project, https://github.com/nflverse/nflverse-data, release `pbp`
- **License:** Creative Commons Attribution 4.0 International (CC BY 4.0), https://creativecommons.org/licenses/by/4.0/

## nfl4th

- **Files:** in `checkpoint8/risk_assessment/action_risk/source_data/`, the files `pre_computed_go_boost.rds`, `fd_model.rds`, `punt_data.rds` and `code_snapshots/nfl4th_helpers.R`; in `checkpoint7/nfl-fourth-down/nfl4th_sources/`, the files `pre_computed_go_boost_downloaded_2026-11-08.rds`, `fd_model_1.0.7.rds` and `wp_model_1.0.7.rds`
- **Source:** https://github.com/nflverse/nfl4th
- **License:** MIT License, Copyright (c) 2021 Ben Baldwin. The project's release pages state no separate terms for the release files.

## nflfastR

- **Files:** `checkpoint8/risk_assessment/action_risk/source_data/code_snapshots/nflfastR_helper_add_ep_wp.R` and `nflfastR_helper_add_nflscrapr_mutations.R`
- **Source:** https://github.com/nflverse/nflfastR
- **License:** MIT License, Copyright (c) 2020 Sebastian Carl; Ben Baldwin

## fastrmodels

- **File:** `checkpoint8/risk_assessment/action_risk/source_data/ep_model.rda`
- **Source:** https://github.com/nflverse/fastrmodels
- **License:** MIT License, Copyright (c) 2021 Sebastian Carl, Ben Baldwin

## The MIT License

The text below applies to the files of nfl4th, nflfastR and fastrmodels, each with its own copyright line above.

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
