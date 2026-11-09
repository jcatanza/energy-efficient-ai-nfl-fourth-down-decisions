import sys
import numpy as np
import pyreadr

df = list(pyreadr.read_r(sys.argv[1]).values())[0]
df["season"] = df["game_id"].str[:4].astype(int)
print("plays per season, last 4:", df.groupby("season").size().tail(4).to_dict())
o = df.dropna(subset=["punt_wp"]).copy()
w = o[["go_wp", "punt_wp", "fg_wp"]].values * 100
s = np.sort(w, axis=1)[:, ::-1]
gap = s[:, 0] - s[:, 1]
best = s[:, 0]
print("plays with all 3 options:", len(o))
for a, b in ((0, 1), (1, 2), (2, 3), (3, 5), (5, 1000)):
    print(
        f"gap {a} to {b} points: {100 * np.mean((gap >= a) & (gap < b)):.1f}%  ({int(((gap >= a) & (gap < b)).sum())})"
    )
decided = (best > 95) | (best < 5)
print(
    "game nearly decided (best option above 95% or below 5%):",
    f"{100 * np.mean(decided):.1f}% of plays",
)
close = gap < 2
print(
    "close (gap<2) plays that are nearly decided:",
    f"{100 * np.mean(decided[close]):.1f}%",
)
live = ~decided
print(
    "among plays not nearly decided: gap<1",
    f"{100 * np.mean(gap[live] < 1):.1f}%",
    "| gap<2",
    f"{100 * np.mean(gap[live] < 2):.1f}%",
    "| gap>=5",
    f"{100 * np.mean(gap[live] >= 5):.1f}%",
    "| n =",
    int(live.sum()),
)
