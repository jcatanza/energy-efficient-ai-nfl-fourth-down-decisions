lib <- file.path(Sys.getenv("HOME"), "R", "library")
.libPaths(c(lib, .libPaths()))
one_play <- tibble::tibble(
  home_team = "GB", away_team = "TB", posteam = "GB", type = "post", season = 2020,
  qtr = 4, quarter_seconds_remaining = 129, ydstogo = 8, yardline_100 = 8,
  score_differential = -8, home_opening_kickoff = 0,
  posteam_timeouts_remaining = 3, defteam_timeouts_remaining = 3
)
res <- nfl4th::add_4th_probs(one_play)
print(as.data.frame(res[, c("first_down_prob", "fg_make_prob", "go_wp", "fg_wp", "punt_wp")]))
