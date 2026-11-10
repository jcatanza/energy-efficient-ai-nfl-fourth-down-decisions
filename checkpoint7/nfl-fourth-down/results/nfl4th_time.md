# Time and cost of nfl4th

nfl4th 1.0.7 on R version 4.3.3 (2024-02-29), on 12th Gen Intel(R) Core(TM) i7-12700H with 20 logical cores and 11.7 GB of memory. It runs on this computer, so it has no fee per call. The first call in a session also downloads the schedule from the nflverse site; the later calls are computing alone.

| Plays | Loading the package (seconds) | First call (seconds) | Later calls, average (seconds) | Seconds per play, later calls |
|---|---|---|---|---|
| study (50) | 1.1 | 3.9 | 1.8 | 0.0351 |
| season (1883) | 0.8 | 9.4 | 6.9 | 0.0037 |
