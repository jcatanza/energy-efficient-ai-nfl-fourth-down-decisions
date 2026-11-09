import numpy as np
import pandas as pd
import pyreadr
import os

DATA = (
    os.environ["NFL_DATA"].rstrip("/") + "/"
)  # data folder: nfl4th/ holds the downloads, rtools/ the R outputs (see README)
D = DATA + "nfl4th/"
# A. how far are real fourth-down field goal tries? (2025 season)
pbp = pd.read_parquet(
    D + "pbp2025.parquet",
    columns=["play_type", "down", "kick_distance", "yardline_100"],
)
fg = pbp[(pbp.play_type == "field_goal") & (pbp.down == 4) & pbp.kick_distance.notna()]
print(
    f"2025 fourth-down field goal tries: {len(fg)}; median kick {fg.kick_distance.median():.0f} yd;",
    f"under 48 yd: {100 * np.mean(fg.kick_distance < 48):.0f}%; 48 or more: {100 * np.mean(fg.kick_distance >= 48):.0f}%;",
    f"taken from inside the 31 (no punt estimate): {100 * np.mean(fg.yardline_100 <= 30):.0f}%",
)
# B. the whole file: 2-action plays (go, field goal) and 3-action plays (plus punt)
df = list(pyreadr.read_r(D + "pre_computed_go_boost.rds").values())[0]
df["season"] = df.game_id.str[:4].astype(int)
w = df[["go_wp", "fg_wp", "punt_wp"]].values * 100  # columns: go, fg, punt
avail = ~np.isnan(w)
wm = np.where(avail, w, -np.inf)
srt = np.sort(wm, axis=1)[:, ::-1]
best, second = srt[:, 0], srt[:, 1]
gap = best - second
live = (best <= 95) & (best >= 5)
df["gap"], df["live"], df["n_opt"] = gap, live, avail.sum(axis=1)
print(
    f"all plays {len(df)}; not nearly decided {int(live.sum())} ({100 * np.mean(live):.1f}%); of those, 3 actions {int((live & (df.n_opt == 3)).sum())}, 2 actions {int((live & (df.n_opt == 2)).sum())}"
)
L = df[live]
print(
    f"live plays: close (<2) {100 * np.mean(L.gap < 2):.1f}%  clear (>=5) {100 * np.mean(L.gap >= 5):.1f}% = {int((L.gap >= 5).sum())} plays"
)
for yr in (2026,):
    d = L[L.season == yr]
    print(
        f"{yr} live plays {len(d)}: close {int((d.gap < 2).sum())}, clear {int((d.gap >= 5).sum())}; clear with 2 actions {int(((d.gap >= 5) & (d.n_opt == 2)).sum())}, with 3 actions {int(((d.gap >= 5) & (d.n_opt == 3)).sum())}"
    )
# deficits of fixed strategies on the live frame
wl, bl, al = w[live], best[live], avail[live]


def mean_def(mask, pick):  # pick: function returning wp of the chosen option per play
    return np.mean((bl - pick)[mask])


rand = np.array([np.nanmean(r) for r in wl])
allm = np.ones(len(wl), bool)
clear = gap[live] >= 5
close = gap[live] < 2
for lab, m in (
    ("all live plays", allm),
    ("close plays", close),
    ("clear plays", clear),
):
    print(
        f"{lab:15s} n={int(m.sum()):6d}  random pick {mean_def(m, rand):.2f}  always go {mean_def(m, wl[:, 0]):.2f}  always field goal {mean_def(m, wl[:, 1]):.2f}",
        f"  always punt (3-action plays only, n={int((m & al[:, 2]).sum())}) {np.mean((bl - wl[:, 2])[m & al[:, 2]]):.2f}",
    )
bi = np.nanargmax(np.where(al, wl, -np.inf), axis=1)
print(
    "best option on live plays: go %.1f%%, field goal %.1f%%, punt %.1f%%"
    % tuple(100 * np.mean(bi == j) for j in range(3))
)
