import numpy as np
import pyreadr
import os

DATA = (
    os.environ["NFL_DATA"].rstrip("/") + "/"
)  # data folder: nfl4th/ holds the downloads, rtools/ the R outputs (see README)
df = list(pyreadr.read_r(DATA + "nfl4th/pre_computed_go_boost.rds").values())[0]
o = df.dropna(subset=["punt_wp"]).copy()
w = o[["go_wp", "punt_wp", "fg_wp"]].values * 100
s = np.sort(w, axis=1)[:, ::-1]
o["gap"] = s[:, 0] - s[:, 1]
o["best"] = s[:, 0]
live = o[(o.best <= 95) & (o.best >= 5)]
for label, d in (
    ("clear", live[(live.gap >= 5) & (live.gap < 7)]),
    ("close", live[live.gap < 1]),
):
    r = d.iloc[0]
    print(
        label,
        r.game_id,
        int(r.play_id),
        f"go {100 * r.go_wp:.1f} punt {100 * r.punt_wp:.1f} fg {100 * r.fg_wp:.1f} gap {r.gap:.1f}",
    )
