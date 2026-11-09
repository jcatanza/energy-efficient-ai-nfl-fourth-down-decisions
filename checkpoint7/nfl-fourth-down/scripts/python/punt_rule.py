import pandas as pd
import pyreadr
import os

DATA = (
    os.environ["NFL_DATA"].rstrip("/") + "/"
)  # data folder: nfl4th/ holds the downloads, rtools/ the R outputs (see README)
D = DATA + "nfl4th/"
pre = list(pyreadr.read_r(D + "pre_computed_go_boost.rds").values())[0]
pbp = pd.read_parquet(
    D + "pbp2025.parquet",
    columns=["game_id", "play_id", "yardline_100", "down", "ydstogo"],
)
m = pre.merge(pbp, on=["game_id", "play_id"], how="inner")
m["has_punt"] = m.punt_wp.notna()
print(
    "2025 plays joined:",
    len(m),
    "| with punt estimate:",
    int(m.has_punt.sum()),
    "| without:",
    int((~m.has_punt).sum()),
)
a = m[m.has_punt].yardline_100
b = m[~m.has_punt].yardline_100
print("yardline_100 WITH punt estimate:    min", a.min(), "max", a.max())
print("yardline_100 WITHOUT punt estimate: min", b.min(), "max", b.max())
print(
    "overlap (plays without a punt estimate at yard lines >= %d): %d"
    % (a.min(), int((b >= a.min()).sum()))
)
print(
    "plays with punt estimate at yard line < 40:",
    int((a < 40).sum()),
    "| at < 35:",
    int((a < 35).sum()),
)
