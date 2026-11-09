lib <- file.path(Sys.getenv("HOME"), "R", "library")
.libPaths(c(lib, .libPaths()))
suppressPackageStartupMessages(library(dplyr))
out <- file.path(getwd(), "variants2")
dir.create(out, showWarnings = FALSE)

pbp <- nflreadr::load_pbp(2025)
orig_load <- nflreadr::load_schedules
s25 <- orig_load() |> filter(season == 2025)
mode_roof <- names(sort(table(s25$roof), decreasing = TRUE))[1]
mean_total <- mean(s25$total_line, na.rm = TRUE)
cat("2025 schedule: roof mode", mode_roof, "| mean total", round(mean_total, 2), "| games", nrow(s25), "\n")

# The package builds roof, spread and total from the schedule, not from the play data.
# We replace the schedule loader so the package sees fixed values.
sched_mod <- function(roof = NULL, spread = NULL, total = NULL) {
  force(roof); force(spread); force(total)
  function(...) {
    s <- orig_load(...)
    if (!is.null(roof))   s$roof <- roof
    if (!is.null(spread)) s$spread_line <- spread
    if (!is.null(total))  s$total_line <- total
    s
  }
}
ns_nr <- asNamespace("nflreadr"); ns_n4 <- asNamespace("nfl4th")
set_sched <- function(fn) {
  assignInNamespace("load_schedules", fn, ns = "nflreadr")
  g <- function() get_games_file()
  environment(g) <- ns_n4
  assignInNamespace(".games_nfl4th", g, ns = "nfl4th")
}
set_pbp <- function(d) {
  d$posteam_timeouts_remaining <- 3L; d$defteam_timeouts_remaining <- 3L
  d$home_opening_kickoff <- 0L
  d
}
keep <- c("game_id", "play_id", "qtr", "half_seconds_remaining", "game_seconds_remaining",
          "yardline_100", "ydstogo", "score_differential", "go_wp", "fg_wp", "punt_wp")
run <- function(nm, d) {
  t0 <- Sys.time()
  res <- nfl4th::add_4th_probs(d) |> filter(down == 4) |> select(any_of(keep))
  write.csv(res, file.path(out, paste0(nm, ".csv")), row.names = FALSE)
  cat(nm, "done in", round(as.numeric(difftime(Sys.time(), t0, units = "mins")), 1), "min;", nrow(res), "rows\n")
}
set_sched(sched_mod());                                   run("base2", pbp)
set_sched(sched_mod(roof = mode_roof));                   run("roof", pbp)
set_sched(sched_mod(spread = 0));                         run("spread", pbp)
set_sched(sched_mod(total = mean_total));                 run("total", pbp)
set_sched(sched_mod(mode_roof, 0, mean_total));           run("all", set_pbp(pbp))
cat("ALL DONE\n")
