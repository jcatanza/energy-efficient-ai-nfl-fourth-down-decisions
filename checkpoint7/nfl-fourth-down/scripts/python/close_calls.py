import sys
import numpy as np
import pyreadr

df = list(pyreadr.read_r(sys.argv[1]).values())[0]
df["season"] = df["game_id"].str[:4].astype(int)
print("plays:", len(df), "seasons:", df.season.min(), "to", df.season.max())
per = df.groupby("season").size()
print("plays per season: min", per.min(), "max", per.max(), "median", int(per.median()))
opts = df[["go_wp", "punt_wp", "fg_wp"]] * 100
print("missing values per option:", {c: int(opts[c].isna().sum()) for c in opts})
# go_boost check: go_wp minus best other option, in points
other = opts[["punt_wp", "fg_wp"]].max(axis=1)
err = (opts["go_wp"] - other - df["go_boost"]).abs().max()
print("max |go_wp - best other - go_boost| (points):", round(float(err), 6))
# gap between the two best available options
srt = np.sort(np.where(opts.isna(), -np.inf, opts.values), axis=1)[:, ::-1]
two = np.isfinite(srt[:, 1])
gap = (srt[:, 0] - srt[:, 1])[two]
print("plays with at least 2 options:", int(two.sum()))
for t in (0.5, 1, 2, 3, 5):
    print(
        f"gap < {t} points: {100 * np.mean(gap < t):.1f}% of plays ({int((gap < t).sum())})"
    )
print("median gap (points):", round(float(np.median(gap)), 2))
three = opts.notna().all(axis=1)
g3 = np.sort(opts[three].values, axis=1)[:, ::-1]
gap3 = g3[:, 0] - g3[:, 1]
print(
    "plays with all 3 options:",
    int(three.sum()),
    "| gap < 2:",
    f"{100 * np.mean(gap3 < 2):.1f}%",
    "| gap < 1:",
    f"{100 * np.mean(gap3 < 1):.1f}%",
)
