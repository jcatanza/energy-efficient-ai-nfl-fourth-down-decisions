import pandas as pd
import os

DATA = (
    os.environ["NFL_DATA"].rstrip("/") + "/"
)  # data folder: nfl4th/ holds the downloads, rtools/ the R outputs (see README)
V = DATA + "rtools/variants/"
base = pd.read_csv(V + "base.csv")
print(
    "did the overrides change the win probabilities at all? (points of winning chance, 4,290 plays)"
)
for nm in ("timeouts", "roof", "spread", "total", "kickoff", "all"):
    v = pd.read_csv(V + nm + ".csv")
    out = []
    for c in ("go_wp", "fg_wp", "punt_wp"):
        d = (100 * (v[c] - base[c])).abs()
        out.append(f"{c[:-3]}: mean {d.mean():.3f} max {d.max():.2f}")
    print(f"  {nm:9s}", " | ".join(out))
