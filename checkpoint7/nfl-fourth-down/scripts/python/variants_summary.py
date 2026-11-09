import numpy as np
import pandas as pd
import pyreadr
import os

DATA = (
    os.environ["NFL_DATA"].rstrip("/") + "/"
)  # data folder: nfl4th/ holds the downloads, rtools/ the R outputs (see README)
S = DATA
V = S + "rtools/variants/"
base = pd.read_csv(V + "base.csv")
pre = list(pyreadr.read_r(S + "nfl4th/pre_computed_go_boost.rds").values())[0]
m = base.merge(pre, on=["game_id", "play_id"], suffixes=("", "_pre"))
print(
    f"2025 fourth downs recomputed: {len(base)}; also in the published file: {len(m)}"
)
for c in ("go_wp", "fg_wp", "punt_wp"):
    d = (m[c] - m[c + "_pre"]).abs()
    both = m[c].notna() & m[c + "_pre"].notna()
    print(
        f"  {c}: largest difference from the published file {100 * d[both].max():.4f} points; missing in one but not the other: {int((m[c].isna() != m[c + '_pre'].isna()).sum())}"
    )

def W(df):
    return df[["go_wp", "fg_wp", "punt_wp"]].values * 100
wb = W(base)
avail = ~np.isnan(wb)
wbm = np.where(avail, wb, -np.inf)
best = wbm.max(axis=1)
srt = np.sort(wbm, axis=1)[:, ::-1]
gap = srt[:, 0] - srt[:, 1]
live = (best <= 95) & (best >= 5)
last5 = base.half_seconds_remaining.values <= 300
groups = {
    "all live plays": live,
    "clear (gap>=5)": live & (gap >= 5),
    "close (gap<2)": live & (gap < 2),
    "last 5 min of a half": live & last5,
    "rest of the half": live & ~last5,
}
print(
    "\nlive plays:",
    int(live.sum()),
    "| clear:",
    int(groups["clear (gap>=5)"].sum()),
    "| close:",
    int(groups["close (gap<2)"].sum()),
    "| last 5 min of a half:",
    int(groups["last 5 min of a half"].sum()),
    "| rest:",
    int(groups["rest of the half"].sum()),
)
rows = []
for nm in ("timeouts", "roof", "spread", "total", "kickoff", "all"):
    v = (
        pd.read_csv(V + nm + ".csv")
        .set_index(["game_id", "play_id"])
        .loc[list(zip(base.game_id, base.play_id))]
    )
    wv = W(v.reset_index())
    wvm = np.where(avail, wv, -np.inf)
    pick = wvm.argmax(axis=1)
    bpick = wbm.argmax(axis=1)
    changed = pick != bpick
    deficit = best - wb[np.arange(len(wb)), pick]
    r = {"input": nm}
    for g, mask in groups.items():
        r[g + " | % changed"] = round(100 * changed[mask].mean(), 1)
        r[g + " | mean deficit"] = round(deficit[mask].mean(), 2)
    rows.append(r)
df = pd.DataFrame(rows).set_index("input")
pd.set_option("display.width", 250)
pd.set_option("display.max_columns", 30)
for g in groups:
    print(f"\n{g}:")
    print(
        df[[g + " | % changed", g + " | mean deficit"]]
        .rename(columns=lambda c: c.split(" | ")[1])
        .to_string()
    )
