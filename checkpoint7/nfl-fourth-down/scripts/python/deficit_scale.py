import sys
import numpy as np
import pyreadr

df = list(pyreadr.read_r(sys.argv[1]).values())[0]
o = df.dropna(subset=["punt_wp"]).copy()
w = o[["go_wp", "punt_wp", "fg_wp"]].values * 100
best = w.max(axis=1)
live = (best <= 95) & (best >= 5)
w, best = w[live], best[live]
gap = np.sort(w, axis=1)[:, ::-1]
gap = gap[:, 0] - gap[:, 1]
print("frame: plays with 3 options and best option between 5% and 95%:", len(w))
print(
    f"mean deficit, pick at random among 3: {np.mean(best - w.mean(axis=1)):.2f} points"
)
for name, j in (("always go for it", 0), ("always punt", 1), ("always field goal", 2)):
    print(f"mean deficit, {name}: {np.mean(best - w[:, j]):.2f} points")
for label, m in (("close (gap<2)", gap < 2), ("clear (gap>=5)", gap >= 5)):
    print(
        f"{label}: {int(m.sum())} plays; random-pick deficit {np.mean((best - w.mean(axis=1))[m]):.2f}; always punt {np.mean((best - w[:, 1])[m]):.2f}; always go {np.mean((best - w[:, 0])[m]):.2f}"
    )
r = df.iloc[0]
print(
    "example row:",
    r.game_id,
    int(r.play_id),
    f"go {100 * r.go_wp:.1f} punt {100 * r.punt_wp:.1f} fg {100 * r.fg_wp:.1f}",
)
