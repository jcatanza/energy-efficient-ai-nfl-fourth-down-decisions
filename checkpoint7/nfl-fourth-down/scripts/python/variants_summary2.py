import numpy as np
import pandas as pd
import os

DATA = (
    os.environ["NFL_DATA"].rstrip("/") + "/"
)  # data folder: nfl4th/ holds the downloads, rtools/ the R outputs (see README)
R = DATA + "rtools/"
base = pd.read_csv(R + "variants/base.csv")
files = {
    "timeouts": "variants/timeouts.csv",
    "kickoff": "variants/kickoff.csv",
    "roof": "variants2/roof.csv",
    "spread": "variants2/spread.csv",
    "total": "variants2/total.csv",
    "all five": "variants2/all.csv",
}
b2 = pd.read_csv(R + "variants2/base2.csv")
print(
    "sanity: patched loader with no change vs base, largest win probability difference (points):",
    round(
        float(
            (
                100
                * (
                    b2[["go_wp", "fg_wp", "punt_wp"]]
                    - base[["go_wp", "fg_wp", "punt_wp"]]
                ).abs()
            )
            .max()
            .max()
        ),
        4,
    ),
)
def W(d):
    return d[["go_wp", "fg_wp", "punt_wp"]].values * 100
wb = W(base)
avail = ~np.isnan(wb)
wbm = np.where(avail, wb, -np.inf)
best = wbm.max(axis=1)
s = np.sort(wbm, axis=1)[:, ::-1]
with np.errstate(invalid="ignore"):
    gap = s[:, 0] - s[:, 1]
live = (best <= 95) & (best >= 5)
last5 = base.half_seconds_remaining.values <= 300
groups = {
    "all live plays": live,
    "clear plays (gap 5+)": live & (gap >= 5),
    "close plays (gap <2)": live & (gap < 2),
    "last 5 min of a half": live & last5,
    "rest of the game": live & ~last5,
}
print("live plays:", {g: int(m.sum()) for g, m in groups.items()})
print(
    "\nHOW MUCH THE WIN PROBABILITIES MOVE (mean absolute change, points; 4,290 plays)"
)
rows = []
for nm, f in files.items():
    v = pd.read_csv(R + f)
    assert (v.game_id.values == base.game_id.values).all() and (
        v.play_id.values == base.play_id.values
    ).all()
    wv = W(v)
    wvm = np.where(avail, wv, -np.inf)
    move = np.nanmean(np.abs(wv - wb)[avail])
    pick, bpick = wvm.argmax(axis=1), wbm.argmax(axis=1)
    changed = pick != bpick
    deficit = best - wb[np.arange(len(wb)), pick]
    r = {"input fixed": nm, "mean move": round(float(move), 3)}
    for g, m in groups.items():
        r[g + " % changed"] = round(100 * changed[m].mean(), 1)
        r[g + " deficit"] = round(float(deficit[m].mean()), 3)
    rows.append(r)
df = pd.DataFrame(rows).set_index("input fixed")
pd.set_option("display.width", 250)
pd.set_option("display.max_columns", 30)
print(df[["mean move"]].to_string())
for g in groups:
    print(
        f"\n{g}: share of plays where the best action changes (%), mean points of winning chance given up"
    )
    print(
        df[[g + " % changed", g + " deficit"]]
        .rename(columns=lambda c: c.replace(g + " ", ""))
        .to_string()
    )
