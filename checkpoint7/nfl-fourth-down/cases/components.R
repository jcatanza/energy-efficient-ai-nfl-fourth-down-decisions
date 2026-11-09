# Computes the two Components numbers with nfl4th, and the three probabilities of winning again.
# Called by build_cases.py:  Rscript components.R SELECTED_PLAYS.csv COMPONENTS.csv META.json
# SELECTED_PLAYS.csv holds the full play-by-play rows of the chosen plays (all columns).
args <- commandArgs(trailingOnly = TRUE)
stopifnot(length(args) == 3)
lib <- file.path(Sys.getenv("HOME"), "R", "library")
.libPaths(c(lib, .libPaths()))
suppressPackageStartupMessages(library(dplyr))

pbp <- read.csv(args[1], na.strings = c("", "NA"), stringsAsFactors = FALSE)
res <- nfl4th::add_4th_probs(pbp)
out <- res |>
  filter(down == 4) |>
  select(game_id, play_id, first_down_prob, fg_make_prob, go_wp, fg_wp, punt_wp)
stopifnot(nrow(out) == nrow(pbp))
write.csv(out, args[2], row.names = FALSE)

meta <- list(r_version = R.version.string, nfl4th_version = as.character(packageVersion("nfl4th")))
writeLines(jsonlite::toJSON(meta, auto_unbox = TRUE, pretty = TRUE), args[3])
