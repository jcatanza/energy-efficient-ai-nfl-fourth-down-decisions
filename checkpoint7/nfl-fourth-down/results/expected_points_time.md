# Time of the expected points and of nfl4th on the 300 plays

Written by costs/time_expected_points.py. Do not edit by hand.

Lu Zhu's expected-points program with xgboost 2.1.4 on one thread, on 12th Gen Intel(R) Core(TM) i7-12700H with 20 logical cores and 11.7 GB of memory. Run 2026-11-30T07:23:48+00:00. It runs on this computer, so it has no fee per call.

| Plays | Loading once (seconds) | Calculation, average of 3 (seconds) | Seconds per play | The program's full run (seconds) |
|---|---|---|---|---|
| 300 | 3.3 | 3.79 | 0.0126 | 9.3 |

All 752 computed values agree with the committed values behind the prompts to within 8.9e-08 points.

The computer has 16 GB of memory installed. The runs used Linux under Windows (WSL 2), which had the smaller amount given above. No graphics card was used.

## nfl4th on the same plays

The expected-points calculation takes each play's success probabilities from nfl4th as given. This table times the full nfl4th run that gives them. Its first call also downloads the schedule, so the average leaves it out. Times on other numbers of plays are in [nfl4th_time.md](nfl4th_time.md).

| nfl4th run | Plays | Loading the package (seconds) | Computing calls, average (seconds) | Seconds per play |
|---|---|---|---|---|
| as it comes | 300 | 1.4 | 3.80 | 0.0127 |
| one thread | 300 | 1.2 | 4.46 | 0.0149 |
