"""Count real fourth-down punts by distance from the opponent's goal line (yardline_100).

Question: how often do real teams punt from 30 or fewer yards out, the zone where the
reference model gives no punt estimate? Reads the nflverse play-by-play files for 2014-2026.
Run: uvx --with pandas --with pyarrow python -I real_punts.py
"""

import glob
import pandas as pd
import os

DATA = (
    os.environ["NFL_DATA"].rstrip("/") + "/"
)  # data folder: nfl4th/ holds the downloads, rtools/ the R outputs (see README)

D = DATA + "nfl4th/"
files = sorted(glob.glob(D + "pbp_all/play_by_play_*.parquet")) + [
    D + "pbp2025.parquet"
]
cols = ["season", "down", "yardline_100", "play_type"]
pbp = pd.concat([pd.read_parquet(f, columns=cols) for f in files], ignore_index=True)
print(
    "files read:",
    len(files),
    "| seasons:",
    sorted(pbp.season.dropna().unique().astype(int).tolist()),
)

fourth = pbp[(pbp.down == 4) & pbp.yardline_100.notna()]
punts = fourth[fourth.play_type == "punt"]
near = punts[punts.yardline_100 <= 30]
print("fourth-down punts:", len(punts))
print(
    "  from 30 or fewer yards out:", len(near), f"({100 * len(near) / len(punts):.2f}%)"
)
print(
    "  from 31 to 35 yards out:",
    int(((punts.yardline_100 >= 31) & (punts.yardline_100 <= 35)).sum()),
)
print("  closest punt, yards from the goal line:", int(punts.yardline_100.min()))

zone = fourth[
    (fourth.yardline_100 <= 30)
    & fourth.play_type.isin(["run", "pass", "punt", "field_goal"])
]
print(
    "fourth-down plays 30 or fewer yards out (run, pass, punt, field goal):", len(zone)
)
print(
    "  of which punts:",
    int((zone.play_type == "punt").sum()),
    f"({100 * (zone.play_type == 'punt').mean():.2f}%)",
)
print("  by play type:", zone.play_type.value_counts().to_dict())
print(
    "punts from 30 or fewer yards out, by yard line:",
    near.yardline_100.astype(int).value_counts().sort_index().to_dict(),
)
