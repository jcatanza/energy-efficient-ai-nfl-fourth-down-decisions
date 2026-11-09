import numpy as np
import pandas as pd
import os

DATA = (
    os.environ["NFL_DATA"].rstrip("/") + "/"
)  # data folder: nfl4th/ holds the downloads, rtools/ the R outputs (see README)
R = DATA
b = pd.read_csv(R + "rtools/variants/base.csv")
v = pd.read_csv(R + "rtools/variants2/spread.csv")
pbp = pd.read_parquet(
    R + "nfl4th/pbp2025.parquet",
    columns=["game_id", "play_id", "spread_line", "posteam", "home_team"],
)
m = b.merge(v, on=["game_id", "play_id"], suffixes=("", "_s")).merge(
    pbp, on=["game_id", "play_id"]
)
m["fav"] = np.where(m.posteam == m.home_team, m.spread_line, -m.spread_line)
chg = np.nanmean(
    100
    * (
        m[["go_wp_s", "fg_wp_s", "punt_wp_s"]].values
        - m[["go_wp", "fg_wp", "punt_wp"]].values
    ),
    axis=1,
)
for lab, mask in (
    ("offense favored by 3 or more", m.fav >= 3),
    ("offense an underdog by 3 or more", m.fav <= -3),
    ("spread within 3 points of even", m.fav.abs() < 3),
):
    print(
        f"{lab:34s} plays {int(mask.sum()):5d}  mean change in probability of winning when spread is set to 0: {np.nanmean(chg[mask.values]):+.1f} percentage points"
    )
