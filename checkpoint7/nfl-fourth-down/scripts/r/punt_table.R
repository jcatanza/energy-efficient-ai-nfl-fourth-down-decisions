.libPaths(c(file.path(Sys.getenv("HOME"), "R", "library"), .libPaths()))
p <- nfl4th:::punt_df
cat("punt table columns:", paste(names(p), collapse = ", "), "\n")
y <- sort(unique(p$yardline_100))
cat("yardline_100 values in the punt table: min", min(y), "max", max(y), "distinct", length(y), "\n")
cat("any gaps between min and max? ", !identical(as.integer(y), as.integer(min(y):max(y))), "\n")
