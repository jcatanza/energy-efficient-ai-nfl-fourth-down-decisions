# Scripts behind the numbers in the NFL fourth-down scope

These scripts produced the numbers in `../scope_nfl_fourth_down_2026-11-07-rev35.md`, the scope posted on Teams on 8 November 2026. They were written on 7 and 8 November 2026. Git does not store the downloaded data; the table under "Data the scripts read" says where to get it.

Three scripts named below, `cost_check.py`, `cost_football.py` and `model_dates.py`, read results of the oil-well work. They stay in the team's private repository, and this public copy leaves them out.

## Before you run anything

1. Make a data folder and point the setting `NFL_DATA` at it, for example `export NFL_DATA=~/nfl-data`. Every Python script that reads data stops with an error if `NFL_DATA` is not set.
2. Put the downloads in `$NFL_DATA/nfl4th/`:
   - `pre_computed_go_boost.rds`, the published estimates;
   - `pbp2025.parquet`, the 2025 play-by-play file;
   - `pbp_all/play_by_play_YYYY.parquet`, the play-by-play files for 2014 to 2024 and 2026;
   - `games.csv`, the schedule;
   - `qwen_tokenizer.json`, the Qwen 2.5 tokenizer file, which `count_tokens.py` reads. `count_tokens2.py` downloads its own tokenizer files.
3. Run the R scripts from `$NFL_DATA/rtools/`. `r/variants.R` and `r/variants2.R` write their results to `variants/` and `variants2/` there, and the summary scripts read them.
4. Run a Python script from any folder with `uvx --with pandas --with numpy --with pyarrow --with pyreadr python -I python/SCRIPT.py`. The token scripts also need `--with tiktoken --with tokenizers`. Eight scripts also need arguments:
   - `read_precomputed.py`, `close_calls.py`, `close_calls2.py` and `deficit_scale.py` take the path of `pre_computed_go_boost.rds`;
   - `cost_check.py`, `cost_football.py` and `model_dates.py` take the path of a saved copy of the OpenRouter model list (`https://openrouter.ai/api/v1/models`);
   - `numbers_check.py` takes two or more Markdown files.
5. R 4.3.3 was installed with `apt`. The R scripts load packages from `~/R/library`, and `r/install.R` installs the package `nfl4th` 1.0.7 there.

The cost and date scripts read the oil results from this repository (`checkpoint5/first_group_results/T07_trrc_cheap7.json`), and the token scripts read `../football_prompt_draft_2026-11-07.txt`. Both paths are worked out from the script's own location, so they need no setting.

## Data the scripts read

| What | Where to get it |
|---|---|
| Published estimates for 51,263 fourth downs (`pre_computed_go_boost.rds`) | https://github.com/nflverse/nfl4th/releases/download/nfl4th_infrastructure/pre_computed_go_boost.rds |
| Play-by-play, one file per season | https://github.com/nflverse/nflverse-data/releases/download/pbp/play_by_play_YYYY.parquet |
| nfl4th source code | https://raw.githubusercontent.com/nflverse/nfl4th/master/R/ |
| NFL schedule (first 2026 game date) | https://raw.githubusercontent.com/nflverse/nfldata/master/data/games.csv |
| OpenRouter model list and prices | https://openrouter.ai/api/v1/models |
| The 168 recorded oil calls | `checkpoint5/first_group_results/T07_trrc_cheap7.json` in this repository |

## Which script produced which number

| Script | What it produced |
|---|---|
| `python/read_precomputed.py` | Reads the published file and prints its columns. |
| `python/frame_stats.py` | Counts of plays (51,263; 40,671 not nearly decided; 3 or 2 actions), shares of close and clear plays, 2026 counts, average deficits of fixed strategies, and the 2025 field goal distances. This is the final version. |
| `python/close_calls.py`, `close_calls2.py`, `deficit_scale.py` | Earlier versions that covered only the 38,031 plays with three actions. `frame_stats.py` supersedes them. |
| `python/punt_rule.py`, `punt_rule_all.py` | The punt rule on 2025 and on all 13 seasons. |
| `python/real_punts.py` | Real fourth-down punts in all 13 seasons: 5 of 28,475 came from 30 or fewer yards out. |
| `python/season26.py` | First 2026 game date and early 2026 counts. |
| `python/pick_example.py` | The two real examples for close and clear plays. |
| `r/install.R`, `r/smoke.R` | Install nfl4th; run it on one play. |
| `r/punt_table.R` | Reads the package's punt table (yard lines 31 to 99). |
| `r/variants.R` | First test of the five extraneous state parameters. It is valid for timeouts and kickoff, but not for roof, spread and total, because the package ignores those columns in the play data. |
| `r/variants2.R` | Corrected test. It replaces the schedule data the package reads, so roof, spread, total and all five together are valid. |
| `python/variants_summary.py` | Summary of the first run. `variants_summary2.py` supersedes it. |
| `python/variants_delta.py` | Shows that the first run changed nothing for roof, spread and total. |
| `python/variants_summary2.py` | The final results table in the scope. |
| `python/spread_gaps.py`, `spread_sign.py`, `spread_example.py` | The 8.6 and 1.3 averages; the favorite and underdog averages; the two real spread plays. |
| `python/timeouts_example.py` | The real timeouts play and the counts of 15 of 738 and 18 of 2,617. |
| `python/count_tokens.py`, `count_tokens2.py` | Token counts of the draft prompt (the second uses all seven tokenizers). |
| `python/cost_check.py` (private repository only) | Pricing of the 168 oil calls ($0.0484 at list prices against $0.0408 billed). Its football estimates for 800 and 1,500 input tokens are early versions; the scope does not use them. |
| `python/cost_football.py` (private repository only) | The trial cost range of $0.13 to $0.50: 233 input tokens with 150-token replies, and 1,000 input tokens with replies as long as the oil work's. |
| `python/model_dates.py` (private repository only), `hf_dates.py` | OpenRouter listing dates of the 15 open-weight models; Hugging Face creation dates of the ten Colab models. |
| `python/numbers_check.py` | Lists every number string of one revision of the scope that is missing from later ones: `python3 python/numbers_check.py OLD.md NEW.md`. |

## Checked when the scripts moved here

On 8 November 2026 the scripts moved into this repository. These changes came with the move:
- one data-folder setting replaced hard-coded folders;
- `ruff format` split lines that held several statements;
- the lint fix removed two unused imports;
- three one-line `lambda` functions became `def` functions.
- after a code review, `cost_football.py` stopped asking for a second argument it never used, and its output now says that 233 is the largest prompt count (Full), not a mean.

Eighteen scripts were run before and after the move on the same data, and they printed the same results. The other six need the internet or the OpenRouter price list, so they were only compiled: `cost_check.py`, `cost_football.py`, `count_tokens.py`, `count_tokens2.py`, `model_dates.py` and `hf_dates.py`.
