lib <- file.path(Sys.getenv("HOME"), "R", "library")
.libPaths(c(lib, .libPaths()))
suppressPackageStartupMessages(library(dplyr))
out <- file.path(getwd(), "variants")
dir.create(out, showWarnings = FALSE)

pbp <- nflreadr::load_pbp(2025)
cat("plays:", nrow(pbp), " fourth downs:", sum(pbp$down == 4, na.rm = TRUE), "\n")
mode_roof <- names(sort(table(pbp$roof), decreasing = TRUE))[1]
mean_total <- mean(pbp$total_line, na.rm = TRUE)
cat("roof mode:", mode_roof, " mean game total:", round(mean_total, 2), "\n")

set_timeouts <- function(d) { d$posteam_timeouts_remaining <- 3L; d$defteam_timeouts_remaining <- 3L; d }
set_roof     <- function(d) { d$roof <- mode_roof; d }
set_spread   <- function(d) { d$spread_line <- 0; d }
set_total    <- function(d) { d$total_line <- mean_total; d }
set_kickoff  <- function(d) { d$home_opening_kickoff <- 0L; d }
variants <- list(
  base     = function(d) d,
  timeouts = set_timeouts,
  roof     = set_roof,
  spread   = set_spread,
  total    = set_total,
  kickoff  = set_kickoff,
  all      = function(d) set_kickoff(set_total(set_spread(set_roof(set_timeouts(d)))))
)
keep <- c("game_id", "play_id", "qtr", "half_seconds_remaining", "game_seconds_remaining",
          "yardline_100", "ydstogo", "score_differential",
          "go_wp", "fg_wp", "punt_wp")
for (nm in names(variants)) {
  t0 <- Sys.time()
  res <- nfl4th::add_4th_probs(variants[[nm]](pbp))
  res <- res |> filter(down == 4) |> select(any_of(keep))
  write.csv(res, file.path(out, paste0(nm, ".csv")), row.names = FALSE)
  cat(nm, "done in", round(as.numeric(difftime(Sys.time(), t0, units = "mins")), 1), "min;", nrow(res), "rows\n")
}
cat("ALL DONE\n")
