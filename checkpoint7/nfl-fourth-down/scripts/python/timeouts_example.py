import numpy as np
import pandas as pd
import os

DATA = (
    os.environ["NFL_DATA"].rstrip("/") + "/"
)  # data folder: nfl4th/ holds the downloads, rtools/ the R outputs (see README)
R = DATA
b = pd.read_csv(R + "rtools/variants/base.csv")
v = pd.read_csv(R + "rtools/variants/timeouts.csv")
pbp = pd.read_parquet(
    R + "nfl4th/pbp2025.parquet",
    columns=[
        "game_id",
        "play_id",
        "posteam_timeouts_remaining",
        "defteam_timeouts_remaining",
        "posteam",
    ],
)
acts = ["go_wp", "fg_wp", "punt_wp"]
w0 = b[acts].values * 100
w1 = v[acts].values * 100
avail = ~np.isnan(w0)
w0m = np.where(avail, w0, -np.inf)
w1m = np.where(avail, w1, -np.inf)
best = w0m.max(axis=1)
live = (best <= 95) & (best >= 5)
late = b.half_seconds_remaining.values <= 300
flip = w0m.argmax(axis=1) != w1m.argmax(axis=1)
for lab, mask in (
    ("last 5 minutes of a half", live & late),
    ("rest of the game", live & ~late),
):
    print(
        f"{lab}: {int(mask.sum())} plays; best action changes on {int((flip & mask).sum())} ({100 * (flip & mask).sum() / mask.sum():.1f}%)"
    )
m = b.assign(flip=flip, live=live, late=late).merge(pbp, on=["game_id", "play_id"])
m[[a + "_t" for a in acts]] = w1
m[acts] = w0
c = m[
    m.flip
    & m.live
    & m.late
    & (m.posteam_timeouts_remaining <= 1)
    & (m.defteam_timeouts_remaining >= 2)
]
r = c.iloc[0] if len(c) else m[m.flip & m.live & m.late].iloc[0]
names = {"go_wp": "try for a first down", "fg_wp": "field goal", "punt_wp": "punt"}
print(
    f"\nExample: game {r.game_id}, play {int(r.play_id)}, quarter {int(r.qtr)}, {int(r.half_seconds_remaining // 60)}:{int(r.half_seconds_remaining % 60):02d} left in the half, {int(r.ydstogo)} to go at the {int(r.yardline_100)}-yard line from the goal line, score difference {int(r.score_differential)}"
)
print(
    f"  real timeouts: offense {int(r.posteam_timeouts_remaining)}, defense {int(r.defteam_timeouts_remaining)}; replaced with 3 and 3"
)
for a in acts:
    if not np.isnan(r[a]):
        print(
            f"  {names[a]:22s} real {r[a]:5.1f}%   timeouts replaced {r[a + '_t']:5.1f}%"
        )
