# The 100 NFL fourth-down cases: review table

Columns:

- **acts**: the number of actions offered. 2 means try for the first down and attempt a field goal. 3 adds the punt.
- **best**: the answer key. It is the action with the highest win probability in the reference model's published estimates.
- **gap pp**: the win probability of the best action minus that of the second-best action, in percentage points. Under 2 is close. 5 or more is clear. From 2 up to 5 is between.
- **first down chance %**: the chance of making the first down. It is one of the two Components numbers.
- **field goal chance %**: the chance that the field goal is good. It is the other Components number.
- **coaches' actual play**: the real play. `no_play` means a penalty cancelled it.
- **coaches' win probability given up (pp)**: the win probability of the best action minus that of the coaches' actual play, in percentage points. A dash means the actual play was not one of the offered actions.

| id | kind | acts | Q | time | to go | ball on | score | best | gap pp | try for a first down / field goal attempt / punt win % | first down chance % | field goal chance % | coaches' actual play | coaches' win probability given up (pp) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| b01 | between | 3 | 4 | 9:45 | 8 | opponent's 36-yard line | tied | field_goal | 3.84 | 48.0 / 51.8 / 44.7 | 34 | 65 | field_goal | 0.00 |
| b02 | between | 3 | 3 | 10:21 | 13 | own 12-yard line | your team leads by 11 points | punt | 4.94 | 69.7 / 65.7 / 74.6 | 18 | 0 | punt | 0.00 |
| b03 | between | 2 | 2 | 5:35 | 10 | opponent's 10-yard line | your team trails by 3 points | field_goal | 2.20 | 38.8 / 41.0 / - | 20 | 97 | field_goal | 0.00 |
| b04 | between | 3 | 2 | 8:49 | 1 | own 43-yard line | your team trails by 7 points | try_for_first_down | 2.63 | 15.1 / 9.3 / 12.4 | 66 | 0 | punt | 2.63 |
| b05 | between | 2 | 2 | 4:12 | 11 | opponent's 29-yard line | your team leads by 10 points | field_goal | 2.56 | 73.4 / 75.9 / - | 22 | 76 | field_goal | 0.00 |
| b06 | between | 3 | 2 | 1:18 | 3 | opponent's 49-yard line | your team trails by 7 points | try_for_first_down | 2.92 | 31.9 / 25.5 / 29.0 | 49 | 15 | punt | 2.92 |
| b07 | between | 2 | 4 | 4:11 | 6 | opponent's 23-yard line | your team trails by 8 points | field_goal | 2.08 | 8.4 / 10.5 / - | 39 | 89 | try_for_first_down | 2.08 |
| b08 | between | 3 | 3 | 3:03 | 8 | own 28-yard line | your team leads by 6 points | punt | 3.03 | 73.2 / 65.1 / 76.3 | 38 | 0 | punt | 0.00 |
| b09 | between | 3 | 2 | 9:24 | 1 | own 44-yard line | your team trails by 4 points | try_for_first_down | 2.50 | 30.5 / 21.6 / 28.0 | 73 | 0 | try_for_first_down | 0.00 |
| b10 | between | 3 | 2 | 2:54 | 13 | own 48-yard line | your team trails by 3 points | punt | 2.04 | 39.5 / 34.0 / 41.6 | 21 | 5 | punt | 0.00 |
| b11 | between | 2 | 4 | 9:03 | 10 | opponent's 14-yard line | your team leads by 10 points | field_goal | 2.19 | 90.2 / 92.4 / - | 24 | 95 | field_goal | 0.00 |
| b12 | between | 3 | 1 | 0:08 | 14 | own 42-yard line | tied | punt | 3.56 | 33.7 / 28.8 / 37.3 | 18 | 0 | punt | 0.00 |
| b13 | between | 3 | 4 | 3:01 | 5 | own 33-yard line | your team trails by 4 points | try_for_first_down | 3.46 | 19.4 / 8.5 / 16.0 | 46 | 0 | punt | 3.46 |
| b14 | between | 2 | 1 | 7:29 | 1 | opponent's 27-yard line | your team trails by 3 points | try_for_first_down | 4.40 | 21.6 / 17.2 / - | 63 | 78 | no_play | - |
| b15 | between | 3 | 2 | 0:07 | 10 | opponent's 39-yard line | your team trails by 9 points | field_goal | 2.48 | 15.5 / 18.0 / 15.0 | 25 | 54 | field_goal | 0.00 |
| b16 | between | 3 | 3 | 14:01 | 17 | own 17-yard line | your team leads by 17 points | punt | 3.53 | 82.7 / 80.4 / 86.2 | 14 | 0 | punt | 0.00 |
| b17 | between | 2 | 3 | 7:05 | 4 | opponent's 7-yard line | your team trails by 10 points | try_for_first_down | 2.45 | 18.3 / 15.8 / - | 41 | 98 | no_play | - |
| b18 | between | 3 | 3 | 1:27 | 7 | own 42-yard line | your team leads by 4 points | punt | 2.46 | 68.7 / 59.2 / 71.1 | 36 | 0 | punt | 0.00 |
| b19 | between | 2 | 4 | 2:21 | 1 | opponent's 20-yard line | your team trails by 8 points | try_for_first_down | 4.24 | 14.2 / 10.0 / - | 67 | 92 | try_for_first_down | 0.00 |
| b20 | between | 3 | 4 | 3:41 | 8 | own 19-yard line | your team leads by 8 points | punt | 4.31 | 81.9 / 74.7 / 86.2 | 32 | 0 | punt | 0.00 |
| b21 | between | 3 | 4 | 11:53 | 10 | opponent's 46-yard line | your team leads by 6 points | punt | 2.54 | 73.9 / 72.3 / 76.5 | 30 | 27 | no_play | - |
| b22 | between | 3 | 2 | 14:14 | 8 | own 14-yard line | tied | punt | 2.02 | 57.8 / 51.0 / 59.9 | 37 | 0 | punt | 0.00 |
| b23 | between | 3 | 3 | 1:23 | 12 | own 4-yard line | your team leads by 13 points | punt | 3.07 | 82.9 / 79.3 / 85.9 | 25 | 0 | punt | 0.00 |
| b24 | between | 2 | 1 | 11:25 | 2 | opponent's 26-yard line | tied | try_for_first_down | 3.46 | 75.5 / 72.0 / - | 55 | 79 | field_goal | 3.46 |
| b25 | between | 2 | 3 | 7:40 | 3 | opponent's 8-yard line | your team trails by 17 points | try_for_first_down | 3.58 | 11.3 / 7.7 / - | 51 | 98 | field_goal | 3.58 |
| b26 | between | 2 | 1 | 4:33 | 12 | opponent's 19-yard line | your team leads by 7 points | field_goal | 2.95 | 77.8 / 80.7 / - | 16 | 93 | field_goal | 0.00 |
| b27 | between | 3 | 4 | 5:13 | 3 | own 42-yard line | your team trails by 9 points | try_for_first_down | 2.19 | 7.3 / 3.0 / 5.1 | 48 | 0 | try_for_first_down | 0.00 |
| b28 | between | 3 | 3 | 1:55 | 14 | opponent's 32-yard line | your team trails by 6 points | field_goal | 4.33 | 14.8 / 19.1 / 13.9 | 14 | 73 | field_goal | 0.00 |
| b29 | between | 2 | 1 | 12:53 | 3 | opponent's 3-yard line | tied | try_for_first_down | 4.80 | 55.1 / 50.3 / - | 38 | 99 | field_goal | 4.80 |
| b30 | between | 3 | 1 | 13:37 | 4 | own 29-yard line | tied | try_for_first_down | 2.09 | 57.1 / 46.3 / 55.1 | 55 | 0 | punt | 2.09 |
| b31 | between | 3 | 1 | 7:47 | 12 | own 38-yard line | your team leads by 3 points | punt | 3.02 | 68.5 / 63.7 / 71.5 | 23 | 0 | no_play | - |
| b32 | between | 2 | 4 | 13:07 | 1 | opponent's 1-yard line | your team leads by 3 points | try_for_first_down | 4.01 | 82.8 / 78.8 / - | 64 | 99 | try_for_first_down | 0.00 |
| b33 | between | 2 | 2 | 7:41 | 16 | opponent's 16-yard line | your team trails by 6 points | field_goal | 3.15 | 28.4 / 31.6 / - | 9 | 93 | field_goal | 0.00 |
| b34 | between | 2 | 2 | 1:56 | 11 | opponent's 11-yard line | your team leads by 7 points | field_goal | 2.88 | 65.8 / 68.7 / - | 14 | 97 | field_goal | 0.00 |
| b35 | between | 3 | 3 | 5:38 | 4 | own 24-yard line | your team leads by 10 points | punt | 2.20 | 73.9 / 66.1 / 76.1 | 45 | 0 | punt | 0.00 |
| b36 | between | 3 | 4 | 7:15 | 12 | own 40-yard line | your team leads by 6 points | punt | 4.65 | 79.1 / 72.9 / 83.8 | 22 | 0 | punt | 0.00 |
| b37 | between | 2 | 3 | 8:12 | 15 | opponent's 17-yard line | your team leads by 10 points | field_goal | 3.80 | 87.4 / 91.2 / - | 14 | 92 | field_goal | 0.00 |
| b38 | between | 2 | 2 | 2:23 | 1 | opponent's 13-yard line | your team trails by 6 points | try_for_first_down | 3.81 | 24.3 / 20.5 / - | 69 | 97 | no_play | - |
| b39 | between | 2 | 3 | 6:29 | 6 | opponent's 19-yard line | tied | field_goal | 2.79 | 32.8 / 35.6 / - | 37 | 93 | field_goal | 0.00 |
| b40 | between | 2 | 4 | 2:00 | 4 | opponent's 13-yard line | your team leads by 6 points | field_goal | 2.98 | 91.1 / 94.1 / - | 44 | 97 | field_goal | 0.00 |
| b41 | between | 2 | 2 | 9:39 | 1 | opponent's 1-yard line | your team leads by 7 points | try_for_first_down | 3.57 | 73.8 / 70.2 / - | 63 | 99 | try_for_first_down | 0.00 |
| b42 | between | 2 | 2 | 7:48 | 1 | opponent's 1-yard line | your team trails by 8 points | try_for_first_down | 4.81 | 31.8 / 27.0 / - | 60 | 99 | try_for_first_down | 0.00 |
| b43 | between | 3 | 1 | 4:35 | 2 | opponent's 48-yard line | tied | try_for_first_down | 3.51 | 64.3 / 56.7 / 60.8 | 58 | 19 | try_for_first_down | 0.00 |
| b44 | between | 2 | 1 | 6:24 | 11 | opponent's 11-yard line | your team leads by 3 points | field_goal | 2.27 | 46.3 / 48.6 / - | 16 | 97 | field_goal | 0.00 |
| b45 | between | 2 | 2 | 2:39 | 10 | opponent's 26-yard line | your team trails by 3 points | field_goal | 2.78 | 35.0 / 37.7 / - | 27 | 79 | field_goal | 0.00 |
| b46 | between | 2 | 2 | 13:37 | 2 | opponent's 17-yard line | tied | field_goal | 2.06 | 76.3 / 78.4 / - | 54 | 92 | field_goal | 0.00 |
| b47 | between | 3 | 3 | 9:16 | 9 | own 46-yard line | your team leads by 9 points | punt | 2.59 | 81.6 / 77.5 / 84.1 | 29 | 0 | punt | 0.00 |
| b48 | between | 3 | 2 | 5:15 | 1 | own 48-yard line | your team leads by 4 points | try_for_first_down | 2.02 | 84.5 / 77.1 / 82.5 | 69 | 4 | try_for_first_down | 0.00 |
| b49 | between | 2 | 2 | 4:46 | 11 | opponent's 16-yard line | your team leads by 10 points | field_goal | 3.29 | 78.0 / 81.2 / - | 19 | 93 | field_goal | 0.00 |
| b50 | between | 3 | 2 | 0:29 | 4 | opponent's 44-yard line | your team trails by 5 points | try_for_first_down | 3.19 | 29.8 / 26.3 / 26.6 | 50 | 45 | no_play | - |
| b51 | between | 3 | 3 | 1:40 | 5 | own 28-yard line | your team trails by 3 points | try_for_first_down | 2.19 | 42.7 / 31.1 / 40.5 | 45 | 0 | punt | 2.19 |
| b52 | between | 2 | 2 | 15:00 | 2 | opponent's 2-yard line | your team trails by 7 points | try_for_first_down | 4.35 | 24.5 / 20.2 / - | 43 | 99 | try_for_first_down | 0.00 |
| b53 | between | 3 | 1 | 4:22 | 13 | own 37-yard line | tied | punt | 3.89 | 37.2 / 31.2 / 41.1 | 20 | 0 | punt | 0.00 |
| b54 | between | 3 | 3 | 3:18 | 1 | own 42-yard line | tied | try_for_first_down | 2.24 | 70.2 / 58.6 / 68.0 | 71 | 0 | try_for_first_down | 0.00 |
| b55 | between | 2 | 2 | 6:23 | 1 | opponent's 12-yard line | your team trails by 1 point | try_for_first_down | 3.75 | 56.0 / 52.2 / - | 67 | 96 | try_for_first_down | 0.00 |
| b56 | between | 3 | 2 | 8:57 | 18 | own 19-yard line | your team trails by 4 points | punt | 2.32 | 14.0 / 12.3 / 16.3 | 10 | 0 | punt | 0.00 |
| b57 | between | 3 | 3 | 13:09 | 4 | opponent's 45-yard line | your team trails by 7 points | try_for_first_down | 3.75 | 31.2 / 26.0 / 27.4 | 46 | 31 | punt | 3.75 |
| b58 | between | 2 | 4 | 1:12 | 7 | opponent's 18-yard line | your team leads by 3 points | field_goal | 2.13 | 89.2 / 91.4 / - | 35 | 94 | field_goal | 0.00 |
| b59 | between | 3 | 1 | 2:34 | 12 | own 31-yard line | your team trails by 3 points | punt | 2.05 | 13.9 / 11.3 / 15.9 | 19 | 0 | punt | 0.00 |
| b60 | between | 3 | 1 | 13:38 | 1 | own 26-yard line | tied | try_for_first_down | 2.12 | 58.1 / 46.5 / 55.9 | 70 | 0 | punt | 2.12 |
| b61 | between | 3 | 1 | 11:04 | 9 | own 26-yard line | tied | punt | 2.91 | 19.1 / 15.8 / 22.0 | 26 | 0 | punt | 0.00 |
| b62 | between | 3 | 4 | 9:46 | 8 | own 13-yard line | your team leads by 5 points | punt | 3.11 | 68.8 / 60.6 / 71.9 | 34 | 0 | punt | 0.00 |
| b63 | between | 2 | 2 | 14:19 | 11 | opponent's 11-yard line | your team trails by 6 points | field_goal | 2.57 | 23.1 / 25.7 / - | 16 | 98 | field_goal | 0.00 |
| b64 | between | 2 | 3 | 13:26 | 2 | opponent's 22-yard line | your team trails by 7 points | try_for_first_down | 3.19 | 41.5 / 38.3 / - | 54 | 85 | field_goal | 3.19 |
| b65 | between | 2 | 3 | 5:05 | 12 | opponent's 15-yard line | your team leads by 10 points | field_goal | 3.29 | 81.1 / 84.4 / - | 13 | 94 | field_goal | 0.00 |
| b66 | between | 3 | 3 | 5:56 | 13 | own 24-yard line | tied | punt | 4.32 | 64.9 / 59.9 / 69.3 | 22 | 0 | punt | 0.00 |
| b67 | between | 2 | 3 | 6:59 | 3 | opponent's 3-yard line | your team trails by 10 points | try_for_first_down | 2.92 | 19.3 / 16.4 / - | 38 | 99 | no_play | - |
| b68 | between | 3 | 3 | 6:26 | 14 | own 27-yard line | your team trails by 6 points | punt | 2.64 | 14.3 / 11.5 / 16.9 | 16 | 0 | punt | 0.00 |
| b69 | between | 3 | 1 | 8:43 | 15 | own 39-yard line | your team leads by 7 points | punt | 2.71 | 72.8 / 69.1 / 75.5 | 17 | 0 | punt | 0.00 |
| b70 | between | 2 | 4 | 9:00 | 2 | opponent's 2-yard line | your team trails by 11 points | try_for_first_down | 4.15 | 14.2 / 10.0 / - | 46 | 99 | try_for_first_down | 0.00 |
| b71 | between | 3 | 1 | 3:03 | 24 | own 12-yard line | tied | punt | 4.78 | 24.7 / 23.1 / 29.5 | 5 | 0 | punt | 0.00 |
| b72 | between | 2 | 2 | 6:58 | 1 | opponent's 18-yard line | tied | try_for_first_down | 3.01 | 67.9 / 64.9 / - | 68 | 94 | try_for_first_down | 0.00 |
| b73 | between | 2 | 4 | 13:33 | 2 | opponent's 25-yard line | your team trails by 4 points | try_for_first_down | 2.76 | 47.0 / 44.2 / - | 55 | 80 | try_for_first_down | 0.00 |
| b74 | between | 2 | 1 | 1:13 | 11 | opponent's 25-yard line | your team leads by 3 points | field_goal | 3.11 | 72.1 / 75.2 / - | 28 | 86 | field_goal | 0.00 |
| b75 | between | 3 | 2 | 10:28 | 9 | own 22-yard line | tied | punt | 2.98 | 64.3 / 59.4 / 67.3 | 30 | 0 | punt | 0.00 |
| b76 | between | 2 | 3 | 10:58 | 9 | opponent's 27-yard line | your team trails by 6 points | field_goal | 2.73 | 17.7 / 20.4 / - | 24 | 78 | field_goal | 0.00 |
| b77 | between | 2 | 3 | 5:02 | 5 | opponent's 27-yard line | your team trails by 10 points | try_for_first_down | 2.89 | 25.6 / 22.7 / - | 44 | 78 | field_goal | 2.89 |
| b78 | between | 3 | 3 | 6:22 | 11 | own 46-yard line | your team leads by 13 points | punt | 2.86 | 85.0 / 81.4 / 87.9 | 26 | 0 | punt | 0.00 |
| b79 | between | 2 | 1 | 4:32 | 13 | opponent's 21-yard line | tied | field_goal | 2.13 | 46.3 / 48.4 / - | 16 | 91 | field_goal | 0.00 |
| b80 | between | 3 | 4 | 1:00 | 7 | own 20-yard line | your team leads by 6 points | punt | 3.80 | 85.8 / 72.3 / 89.6 | 42 | 0 | punt | 0.00 |
| b81 | between | 3 | 3 | 3:48 | 10 | own 40-yard line | your team trails by 3 points | punt | 2.47 | 26.0 / 19.6 / 28.5 | 25 | 0 | punt | 0.00 |
| b82 | between | 2 | 4 | 14:13 | 12 | opponent's 15-yard line | your team trails by 11 points | field_goal | 2.50 | 12.5 / 15.0 / - | 16 | 94 | field_goal | 0.00 |
| b83 | between | 2 | 3 | 11:41 | 7 | opponent's 23-yard line | your team leads by 3 points | field_goal | 2.29 | 52.6 / 54.9 / - | 36 | 89 | no_play | - |
| b84 | between | 3 | 1 | 6:24 | 14 | own 33-yard line | your team trails by 7 points | punt | 2.13 | 15.5 / 12.6 / 17.6 | 16 | 0 | punt | 0.00 |
| b85 | between | 2 | 4 | 2:04 | 2 | opponent's 10-yard line | your team trails by 8 points | try_for_first_down | 3.52 | 9.1 / 5.6 / - | 50 | 97 | try_for_first_down | 0.00 |
| b86 | between | 2 | 1 | 5:25 | 1 | opponent's 19-yard line | tied | try_for_first_down | 4.54 | 53.4 / 48.9 / - | 64 | 93 | try_for_first_down | 0.00 |
| b87 | between | 2 | 1 | 7:42 | 1 | opponent's 23-yard line | tied | try_for_first_down | 3.54 | 62.3 / 58.8 / - | 68 | 89 | no_play | - |
| b88 | between | 3 | 2 | 0:01 | 1 | opponent's 49-yard line | tied | field_goal | 2.61 | 61.5 / 64.1 / 61.3 | 68 | 20 | try_for_first_down | 2.61 |
| b89 | between | 2 | 2 | 8:20 | 2 | opponent's 2-yard line | your team trails by 7 points | try_for_first_down | 2.31 | 11.9 / 9.6 / - | 42 | 99 | try_for_first_down | 0.00 |
| b90 | between | 2 | 1 | 2:34 | 3 | opponent's 8-yard line | tied | try_for_first_down | 3.69 | 68.5 / 64.8 / - | 50 | 98 | try_for_first_down | 0.00 |
| b91 | between | 2 | 2 | 3:31 | 19 | opponent's 19-yard line | your team leads by 7 points | field_goal | 3.89 | 80.8 / 84.7 / - | 5 | 89 | field_goal | 0.00 |
| b92 | between | 2 | 3 | 0:04 | 1 | opponent's 22-yard line | your team trails by 6 points | try_for_first_down | 4.44 | 29.1 / 24.7 / - | 67 | 90 | try_for_first_down | 0.00 |
| b93 | between | 3 | 3 | 0:18 | 16 | own 18-yard line | your team trails by 2 points | punt | 3.96 | 39.8 / 34.4 / 43.8 | 16 | 0 | punt | 0.00 |
| b94 | between | 2 | 3 | 7:00 | 11 | opponent's 11-yard line | your team leads by 9 points | field_goal | 2.01 | 86.8 / 88.8 / - | 15 | 97 | field_goal | 0.00 |
| b95 | between | 3 | 3 | 0:14 | 6 | own 45-yard line | your team leads by 7 points | punt | 2.10 | 69.7 / 59.7 / 71.8 | 37 | 0 | punt | 0.00 |
| b96 | between | 3 | 1 | 11:20 | 4 | opponent's 47-yard line | tied | try_for_first_down | 3.70 | 56.5 / 49.6 / 52.8 | 53 | 23 | punt | 3.70 |
| b97 | between | 2 | 2 | 1:26 | 10 | opponent's 10-yard line | your team trails by 3 points | field_goal | 3.28 | 55.9 / 59.2 / - | 23 | 98 | field_goal | 0.00 |
| b98 | between | 3 | 4 | 5:09 | 24 | own 1-yard line | your team trails by 3 points | punt | 4.07 | 11.0 / 10.3 / 15.0 | 4 | 0 | punt | 0.00 |
| b99 | between | 2 | 2 | 1:06 | 5 | opponent's 22-yard line | your team leads by 6 points | field_goal | 2.20 | 76.2 / 78.4 / - | 41 | 85 | field_goal | 0.00 |
| b100 | between | 3 | 3 | 5:11 | 5 | own 31-yard line | your team leads by 7 points | punt | 3.86 | 57.0 / 46.5 / 60.8 | 39 | 0 | punt | 0.00 |
