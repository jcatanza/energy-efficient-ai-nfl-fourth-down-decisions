import numpy as np
import pandas as pd
import os

DATA = (
    os.environ["NFL_DATA"].rstrip("/") + "/"
)  # data folder: nfl4th/ holds the downloads, rtools/ the R outputs (see README)
R = DATA + "rtools/"
b = pd.read_csv(R + "variants/base.csv")
v = pd.read_csv(R + "variants2/spread.csv")
def W(d):
    return d[["go_wp", "fg_wp", "punt_wp"]].values * 100
wb, wv = W(b), W(v)
print(
    "mean absolute change in each action's winning chance:",
    round(float(np.nanmean(np.abs(wv - wb))), 2),
    "points",
)
pairs = [(0, 1), (0, 2), (1, 2)]
chg = []
for i, j in pairs:
    d = (wv[:, i] - wv[:, j]) - (wb[:, i] - wb[:, j])
    chg.append(np.abs(d[~np.isnan(d)]))
allchg = np.concatenate(chg)
print(
    "mean absolute change in the GAP between two actions:",
    round(float(allchg.mean()), 2),
    "points; 95th percentile",
    round(float(np.percentile(allchg, 95)), 2),
    "; largest",
    round(float(allchg.max()), 2),
)
avail = ~np.isnan(wb)
best = np.where(avail, wb, -np.inf).max(axis=1)
s = np.sort(np.where(avail, wb, -np.inf), axis=1)[:, ::-1]
with np.errstate(invalid="ignore"):
    gap = s[:, 0] - s[:, 1]
live = (best <= 95) & (best >= 5)
clear = live & (gap >= 5)
print(
    "clear plays:",
    int(clear.sum()),
    "| largest change in the gap among clear plays' two best actions is covered above; best action changed on clear plays:",
    int(
        (
            np.where(avail, wv, -np.inf).argmax(axis=1)
            != np.where(avail, wb, -np.inf).argmax(axis=1)
        )[clear].sum()
    ),
)
