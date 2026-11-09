import glob
import pandas as pd
import pyreadr
import os

DATA = (
    os.environ["NFL_DATA"].rstrip("/") + "/"
)  # data folder: nfl4th/ holds the downloads, rtools/ the R outputs (see README)
D = DATA + "nfl4th/"
pre = list(pyreadr.read_r(D + "pre_computed_go_boost.rds").values())[0]
files = sorted(glob.glob(D + "pbp_all/play_by_play_*.parquet")) + [
    D + "pbp2025.parquet"
]
pbp = pd.concat(
    [pd.read_parquet(f, columns=["game_id", "play_id", "yardline_100"]) for f in files]
)
m = pre.merge(pbp, on=["game_id", "play_id"], how="left")
print(
    "plays in the file:",
    len(pre),
    "| matched to a season's play data:",
    int(m.yardline_100.notna().sum()),
    "| unmatched:",
    int(m.yardline_100.isna().sum()),
)
m = m[m.yardline_100.notna()]
has = m.punt_wp.notna()
print("seasons read:", len(files))
print(
    "WITH a punt estimate:    yardline_100 from",
    m[has].yardline_100.min(),
    "to",
    m[has].yardline_100.max(),
    "| plays",
    int(has.sum()),
)
print(
    "WITHOUT a punt estimate: yardline_100 from",
    m[~has].yardline_100.min(),
    "to",
    m[~has].yardline_100.max(),
    "| plays",
    int((~has).sum()),
)
print(
    "missing punt estimate at 31 or more yards out:",
    int((~has & (m.yardline_100 >= 31)).sum()),
)
print(
    "punt estimate present at 30 or fewer yards out:",
    int((has & (m.yardline_100 <= 30)).sum()),
)
