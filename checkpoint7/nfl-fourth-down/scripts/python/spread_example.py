import numpy as np
import pandas as pd
import os

DATA = (
    os.environ["NFL_DATA"].rstrip("/") + "/"
)  # data folder: nfl4th/ holds the downloads, rtools/ the R outputs (see README)
R = S = DATA
b = pd.read_csv(R + "rtools/variants/base.csv")
v = pd.read_csv(R + "rtools/variants2/spread.csv")
pbp = pd.read_parquet(
    R + "nfl4th/pbp2025.parquet",
    columns=["game_id", "play_id", "spread_line", "posteam", "home_team"],
)
m = b.merge(v, on=["game_id", "play_id"], suffixes=("", "_s")).merge(
    pbp, on=["game_id", "play_id"]
)
m["off_fav"] = np.where(
    m.posteam == m.home_team, m.spread_line, -m.spread_line
)  # points the offense is favored by
for c in ("go_wp", "fg_wp", "punt_wp"):
    m[c], m[c + "_s"] = m[c] * 100, m[c + "_s"] * 100
m = m.dropna(subset=["punt_wp"])
acts = ["go_wp", "fg_wp", "punt_wp"]
w0, w1 = m[acts].values, m[[a + "_s" for a in acts]].values
srt = np.sort(w0, axis=1)[:, ::-1]
m["gap"] = srt[:, 0] - srt[:, 1]
m["best0"] = srt[:, 0]
m["flip"] = w0.argmax(axis=1) != w1.argmax(axis=1)
m["move"] = np.abs(w1 - w0).mean(axis=1)
live = (m.best0 > 5) & (m.best0 < 95)


def show(r, label):
    names = ["try for a first down", "field goal", "punt"]
    print(
        f"\n{label}: game {r.game_id}, play {int(r.play_id)}; the offense is favored by {r.off_fav:.1f} points"
    )
    for i, n in enumerate(names):
        a = ["go_wp", "fg_wp", "punt_wp"][i]
        print(
            f"   {n:22s} real spread {r[a]:5.1f}%   spread set to 0: {r[a + '_s']:5.1f}%   change {r[a + '_s'] - r[a]:+5.1f}"
        )
    print(
        f"   gap between the two best actions: {r.gap:.1f} points with the real spread"
    )


cl = m[
    live & (m.gap >= 5) & (m.off_fav >= 8) & ((m.move - 8.6).abs() < 1.5)
].sort_values("move", ascending=False)
show(cl.iloc[0], "CLEAR PLAY (best action stays the same)")
fl = m[live & m.flip & (m.gap < 2) & (m.off_fav.abs() >= 8)].iloc[0]
show(fl, "CLOSE PLAY (best action flips)")
