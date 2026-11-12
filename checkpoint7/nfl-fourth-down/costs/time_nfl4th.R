# Times nfl4th on a set of fourth-down plays. Called by time_nfl4th.py:
#   Rscript time_nfl4th.R PLAYS.csv TIMES.json REPEATS
# PLAYS.csv holds the full play-by-play rows of the plays (all columns).
# It times loading the package, then REPEATS calls of add_4th_probs on all the plays in one
# session. The first call also downloads the schedule (roof, spread, total) from the nflverse
# site, so it includes network time; the later calls show the computing time alone.
args <- commandArgs(trailingOnly = TRUE)
stopifnot(length(args) == 3)
lib <- file.path(Sys.getenv("HOME"), "R", "library")
.libPaths(c(lib, .libPaths()))

t_load <- system.time(suppressPackageStartupMessages(library(nfl4th)))[["elapsed"]]
pbp <- read.csv(args[1], na.strings = c("", "NA"), stringsAsFactors = FALSE)
repeats <- as.integer(args[3])
calls <- numeric(repeats)
for (i in seq_len(repeats)) {
  calls[i] <- system.time(res <- nfl4th::add_4th_probs(pbp))[["elapsed"]]
}
stopifnot(sum(res$down == 4) == nrow(pbp))

out <- list(
  plays = nrow(pbp),
  load_seconds = t_load,
  call_seconds = calls,
  r_version = R.version.string,
  nfl4th_version = as.character(packageVersion("nfl4th"))
)
writeLines(jsonlite::toJSON(out, auto_unbox = TRUE, pretty = TRUE, digits = 4), args[2])
