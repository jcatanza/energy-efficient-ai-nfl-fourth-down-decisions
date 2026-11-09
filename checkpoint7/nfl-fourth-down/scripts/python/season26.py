import csv
import numpy as np
import pyreadr
import os

DATA = (
    os.environ["NFL_DATA"].rstrip("/") + "/"
)  # data folder: nfl4th/ holds the downloads, rtools/ the R outputs (see README)
S = DATA + "nfl4th/"
# 1. first 2026 game date and latest 2026 game date in the schedule file
rows = [r for r in csv.DictReader(open(S + "games.csv")) if r["season"] == "2026"]
days = sorted(r["gameday"] for r in rows if r["gameday"])
print(
    "2026 schedule rows:",
    len(rows),
    "| first gameday:",
    days[0],
    "| last gameday in file:",
    days[-1],
)
# 2. best-option shares and 2026 strata
df = list(pyreadr.read_r(S + "pre_computed_go_boost.rds").values())[0]
df["season"] = df["game_id"].str[:4].astype(int)
o = df.dropna(subset=["punt_wp"]).copy()
w = o[["go_wp", "punt_wp", "fg_wp"]].values * 100
best_idx = w.argmax(axis=1)
print(
    "best option among 38,031 plays: go %.1f%%, punt %.1f%%, field goal %.1f%%"
    % tuple(100 * np.mean(best_idx == j) for j in range(3))
)
s = np.sort(w, axis=1)[:, ::-1]
gap = s[:, 0] - s[:, 1]
best = s[:, 0]
live = (best <= 95) & (best >= 5)
o = o.assign(gap=gap, live=live)
for yr in (2026, 2025):
    d = o[(o.season == yr) & o.live]
    print(
        f"{yr}: plays with 3 options and not nearly decided: {len(d)}; close (gap<2): {int((d.gap < 2).sum())}; clear (gap>=5): {int((d.gap >= 5).sum())}"
    )
# 3. plays without a punt estimate: how the go/fg values look
n = df[df.punt_wp.isna()]
print(
    "plays with no punt estimate:",
    len(n),
    "| share where field goal is best of go/fg: %.1f%%"
    % (100 * np.mean(n.fg_wp > n.go_wp)),
)
