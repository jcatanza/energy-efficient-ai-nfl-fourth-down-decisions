# The 200 NFL fourth-down cases: review table

Columns:

- **acts**: the number of actions offered. 2 means try for the first down and attempt a field goal. 3 adds the punt.
- **best**: the answer key. It is the action with the highest win probability in the reference model's published estimates.
- **gap pp**: the win probability of the best action minus that of the second-best action, in percentage points. Under 2 is close. 5 or more is clear.
- **first down chance %**: the chance of making the first down. It is one of the two Components numbers.
- **field goal chance %**: the chance that the field goal is good. It is the other Components number.
- **coaches' actual play**: the real play. `no_play` means a penalty cancelled it.
- **coaches' win probability given up (pp)**: the win probability of the best action minus that of the coaches' actual play, in percentage points. A dash means the actual play was not one of the offered actions.

| id | kind | acts | Q | time | to go | ball on | score | best | gap pp | try for a first down / field goal attempt / punt win % | first down chance % | field goal chance % | coaches' actual play | coaches' win probability given up (pp) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| c01 | close | 2 | 1 | 6:13 | 9 | opponent's 28-yard line | your team trails by 7 points | field_goal | 0.84 | 56.1 / 56.9 / - | 31 | 77 | field_goal | 0.00 |
| c02 | clear | 3 | 4 | 0:21 | 1 | opponent's 36-yard line | your team trails by 1 point | field_goal | 20.01 | 39.7 / 59.7 / 0.1 | 67 | 70 | field_goal | 0.00 |
| c03 | clear | 3 | 4 | 5:17 | 20 | own 14-yard line | your team leads by 7 points | punt | 10.14 | 60.2 / 56.1 / 70.3 | 7 | 0 | punt | 0.00 |
| c04 | close | 3 | 1 | 1:12 | 5 | own 25-yard line | your team leads by 4 points | punt | 1.11 | 79.6 / 74.0 / 80.7 | 44 | 0 | punt | 0.00 |
| c05 | close | 2 | 4 | 2:00 | 2 | opponent's 25-yard line | tied | try_for_first_down | 1.27 | 58.3 / 57.0 / - | 57 | 80 | field_goal | 1.27 |
| c06 | clear | 2 | 4 | 3:44 | 8 | opponent's 29-yard line | tied | field_goal | 7.23 | 49.9 / 57.1 / - | 32 | 76 | field_goal | 0.00 |
| c07 | close | 2 | 2 | 8:21 | 10 | opponent's 24-yard line | your team trails by 7 points | field_goal | 1.08 | 22.2 / 23.3 / - | 25 | 88 | field_goal | 0.00 |
| c08 | clear | 2 | 1 | 9:14 | 1 | opponent's 1-yard line | tied | try_for_first_down | 7.53 | 67.6 / 60.1 / - | 60 | 99 | try_for_first_down | 0.00 |
| c09 | close | 3 | 2 | 0:57 | 3 | opponent's 47-yard line | your team leads by 7 points | try_for_first_down | 1.03 | 73.6 / 68.1 / 72.6 | 49 | 23 | punt | 1.03 |
| c10 | clear | 2 | 2 | 0:14 | 16 | opponent's 21-yard line | your team leads by 6 points | field_goal | 5.47 | 73.8 / 79.3 / - | 11 | 86 | field_goal | 0.00 |
| c11 | clear | 3 | 3 | 5:22 | 32 | own 12-yard line | your team leads by 8 points | punt | 7.99 | 65.0 / 63.0 / 73.0 | 2 | 0 | punt | 0.00 |
| c12 | clear | 3 | 4 | 2:00 | 1 | opponent's 49-yard line | your team leads by 3 points | try_for_first_down | 11.60 | 88.1 / 67.3 / 76.5 | 65 | 15 | try_for_first_down | 0.00 |
| c13 | close | 2 | 2 | 5:06 | 5 | opponent's 14-yard line | your team leads by 4 points | field_goal | 0.71 | 65.1 / 65.8 / - | 38 | 95 | field_goal | 0.00 |
| c14 | clear | 2 | 3 | 3:46 | 1 | opponent's 1-yard line | your team trails by 10 points | try_for_first_down | 6.11 | 31.1 / 25.0 / - | 61 | 99 | try_for_first_down | 0.00 |
| c15 | close | 2 | 1 | 0:55 | 8 | opponent's 12-yard line | your team trails by 7 points | try_for_first_down | 1.00 | 23.6 / 22.6 / - | 31 | 97 | field_goal | 1.00 |
| c16 | close | 3 | 4 | 14:55 | 8 | own 31-yard line | tied | punt | 1.90 | 59.1 / 50.2 / 61.0 | 35 | 0 | punt | 0.00 |
| c17 | close | 3 | 3 | 13:37 | 5 | own 42-yard line | your team leads by 3 points | punt | 0.24 | 52.7 / 41.5 / 52.9 | 43 | 0 | punt | 0.00 |
| c18 | close | 3 | 1 | 4:24 | 5 | own 35-yard line | your team trails by 10 points | try_for_first_down | 1.50 | 18.5 / 12.4 / 17.0 | 49 | 0 | punt | 1.50 |
| c19 | close | 2 | 4 | 1:32 | 1 | opponent's 1-yard line | tied | try_for_first_down | 1.17 | 72.0 / 70.8 / - | 58 | 99 | try_for_first_down | 0.00 |
| c20 | close | 2 | 2 | 11:13 | 1 | opponent's 27-yard line | your team trails by 3 points | try_for_first_down | 0.74 | 39.5 / 38.8 / - | 65 | 83 | try_for_first_down | 0.00 |
| c21 | clear | 3 | 1 | 1:46 | 23 | own 19-yard line | your team trails by 3 points | punt | 5.35 | 36.2 / 34.1 / 41.6 | 5 | 0 | punt | 0.00 |
| c22 | clear | 3 | 4 | 3:52 | 1 | own 46-yard line | your team trails by 3 points | try_for_first_down | 11.03 | 42.4 / 19.7 / 31.4 | 69 | 0 | no_play | - |
| c23 | close | 3 | 3 | 10:18 | 2 | opponent's 42-yard line | your team leads by 10 points | try_for_first_down | 0.25 | 91.9 / 91.7 / 91.0 | 58 | 56 | try_for_first_down | 0.00 |
| c24 | clear | 2 | 3 | 8:26 | 9 | opponent's 20-yard line | tied | field_goal | 5.29 | 63.1 / 68.4 / - | 28 | 88 | field_goal | 0.00 |
| c25 | clear | 2 | 2 | 1:56 | 1 | opponent's 1-yard line | your team trails by 14 points | try_for_first_down | 5.18 | 23.9 / 18.7 / - | 60 | 99 | try_for_first_down | 0.00 |
| c26 | clear | 3 | 3 | 1:49 | 3 | own 43-yard line | your team trails by 14 points | try_for_first_down | 5.35 | 17.3 / 8.9 / 11.9 | 55 | 0 | try_for_first_down | 0.00 |
| c27 | clear | 2 | 2 | 1:19 | 1 | opponent's 1-yard line | your team trails by 8 points | try_for_first_down | 5.59 | 39.8 / 34.3 / - | 60 | 99 | try_for_first_down | 0.00 |
| c28 | close | 2 | 4 | 6:42 | 2 | opponent's 26-yard line | your team leads by 5 points | field_goal | 0.58 | 79.1 / 79.7 / - | 51 | 79 | field_goal | 0.00 |
| c29 | clear | 2 | 1 | 6:17 | 1 | opponent's 1-yard line | tied | try_for_first_down | 5.54 | 33.1 / 27.6 / - | 60 | 99 | try_for_first_down | 0.00 |
| c30 | clear | 2 | 3 | 3:02 | 17 | opponent's 23-yard line | your team leads by 11 points | field_goal | 5.40 | 74.1 / 79.5 / - | 9 | 89 | field_goal | 0.00 |
| c31 | close | 3 | 1 | 13:00 | 6 | opponent's 48-yard line | tied | punt | 0.59 | 80.1 / 77.9 / 80.6 | 41 | 25 | punt | 0.00 |
| c32 | close | 3 | 1 | 1:20 | 9 | own 48-yard line | your team trails by 3 points | punt | 0.96 | 32.3 / 27.8 / 33.2 | 27 | 4 | punt | 0.00 |
| c33 | clear | 2 | 4 | 0:22 | 11 | opponent's 20-yard line | your team trails by 4 points | try_for_first_down | 16.03 | 16.0 / 0.0 / - | 23 | 88 | try_for_first_down | 0.00 |
| c34 | close | 3 | 1 | 1:51 | 6 | own 24-yard line | tied | punt | 0.99 | 56.3 / 49.0 / 57.3 | 41 | 0 | punt | 0.00 |
| c35 | close | 3 | 4 | 13:21 | 1 | own 41-yard line | your team leads by 11 points | try_for_first_down | 1.44 | 89.9 / 81.0 / 88.5 | 66 | 0 | punt | 1.44 |
| c36 | close | 3 | 1 | 12:59 | 5 | own 33-yard line | tied | punt | 0.10 | 54.5 / 45.8 / 54.6 | 47 | 0 | punt | 0.00 |
| c37 | clear | 3 | 3 | 12:08 | 1 | opponent's 35-yard line | your team trails by 6 points | try_for_first_down | 5.58 | 41.6 / 36.0 / 31.4 | 75 | 72 | no_play | - |
| c38 | clear | 3 | 1 | 12:28 | 25 | own 20-yard line | tied | punt | 6.55 | 44.8 / 42.2 / 51.4 | 4 | 0 | punt | 0.00 |
| c39 | clear | 3 | 2 | 1:24 | 10 | own 2-yard line | your team leads by 7 points | punt | 5.41 | 38.7 / 34.8 / 44.1 | 21 | 0 | punt | 0.00 |
| c40 | close | 2 | 3 | 2:34 | 8 | opponent's 16-yard line | your team trails by 5 points | try_for_first_down | 1.07 | 27.7 / 26.7 / - | 27 | 93 | no_play | - |
| c41 | close | 2 | 4 | 15:00 | 1 | opponent's 30-yard line | your team trails by 16 points | try_for_first_down | 0.52 | 5.0 / 4.5 / - | 66 | 75 | try_for_first_down | 0.00 |
| c42 | clear | 3 | 3 | 12:04 | 9 | own 26-yard line | your team leads by 10 points | punt | 5.34 | 59.2 / 53.5 / 64.5 | 27 | 0 | punt | 0.00 |
| c43 | clear | 2 | 4 | 6:59 | 10 | opponent's 22-yard line | your team trails by 3 points | field_goal | 5.85 | 37.8 / 43.6 / - | 26 | 85 | field_goal | 0.00 |
| c44 | close | 2 | 2 | 10:00 | 10 | opponent's 10-yard line | your team trails by 7 points | field_goal | 0.43 | 8.2 / 8.7 / - | 17 | 97 | field_goal | 0.00 |
| c45 | clear | 3 | 1 | 1:59 | 21 | own 24-yard line | your team leads by 4 points | punt | 6.88 | 58.7 / 55.8 / 65.6 | 7 | 0 | punt | 0.00 |
| c46 | close | 2 | 2 | 2:24 | 3 | opponent's 22-yard line | your team trails by 3 points | try_for_first_down | 0.71 | 67.8 / 67.0 / - | 48 | 85 | field_goal | 0.71 |
| c47 | clear | 2 | 3 | 10:02 | 1 | opponent's 7-yard line | your team trails by 10 points | try_for_first_down | 6.48 | 34.7 / 28.2 / - | 64 | 98 | try_for_first_down | 0.00 |
| c48 | close | 2 | 1 | 9:47 | 21 | opponent's 26-yard line | tied | field_goal | 1.28 | 83.2 / 84.5 / - | 10 | 84 | field_goal | 0.00 |
| c49 | clear | 3 | 4 | 8:14 | 1 | own 37-yard line | tied | try_for_first_down | 5.96 | 64.1 / 46.1 / 58.1 | 72 | 0 | punt | 5.96 |
| c50 | close | 3 | 3 | 10:03 | 12 | opponent's 49-yard line | your team trails by 14 points | punt | 0.57 | 7.5 / 7.1 / 8.1 | 21 | 15 | no_play | - |
| c51 | close | 2 | 2 | 12:41 | 7 | opponent's 25-yard line | your team trails by 4 points | try_for_first_down | 0.48 | 54.4 / 53.9 / - | 43 | 80 | field_goal | 0.48 |
| c52 | clear | 3 | 3 | 5:19 | 16 | own 38-yard line | your team leads by 5 points | punt | 5.18 | 72.5 / 68.4 / 77.7 | 13 | 0 | punt | 0.00 |
| c53 | close | 2 | 1 | 2:04 | 7 | opponent's 18-yard line | your team leads by 4 points | field_goal | 0.84 | 84.4 / 85.2 / - | 35 | 91 | field_goal | 0.00 |
| c54 | close | 2 | 2 | 0:53 | 3 | opponent's 6-yard line | your team leads by 10 points | try_for_first_down | 1.11 | 81.8 / 80.7 / - | 46 | 99 | field_goal | 1.11 |
| c55 | clear | 3 | 3 | 11:52 | 23 | own 27-yard line | your team leads by 4 points | punt | 5.19 | 71.9 / 68.9 / 77.1 | 6 | 0 | punt | 0.00 |
| c56 | clear | 3 | 3 | 5:33 | 19 | own 25-yard line | your team leads by 8 points | punt | 7.68 | 68.1 / 64.7 / 75.8 | 9 | 0 | no_play | - |
| c57 | clear | 2 | 4 | 8:30 | 1 | opponent's 8-yard line | your team trails by 3 points | try_for_first_down | 5.75 | 54.4 / 48.6 / - | 68 | 98 | try_for_first_down | 0.00 |
| c58 | clear | 3 | 4 | 8:26 | 2 | own 28-yard line | your team trails by 3 points | try_for_first_down | 7.15 | 39.7 / 24.2 / 32.6 | 58 | 0 | punt | 7.15 |
| c59 | close | 3 | 3 | 10:58 | 2 | opponent's 37-yard line | your team trails by 9 points | try_for_first_down | 0.22 | 17.7 / 17.5 / 14.2 | 53 | 62 | field_goal | 0.22 |
| c60 | close | 2 | 2 | 2:08 | 3 | opponent's 20-yard line | your team leads by 4 points | try_for_first_down | 1.56 | 71.4 / 69.8 / - | 53 | 92 | field_goal | 1.56 |
| c61 | close | 3 | 1 | 0:08 | 9 | own 47-yard line | tied | punt | 1.42 | 36.3 / 30.2 / 37.7 | 31 | 0 | no_play | - |
| c62 | clear | 3 | 1 | 6:12 | 1 | own 30-yard line | your team trails by 3 points | try_for_first_down | 5.73 | 51.0 / 37.0 / 45.3 | 76 | 0 | try_for_first_down | 0.00 |
| c63 | close | 2 | 2 | 14:02 | 3 | opponent's 3-yard line | your team leads by 7 points | field_goal | 0.14 | 63.0 / 63.2 / - | 35 | 99 | try_for_first_down | 0.14 |
| c64 | close | 2 | 2 | 14:08 | 2 | opponent's 2-yard line | your team leads by 7 points | try_for_first_down | 1.55 | 86.2 / 84.6 / - | 45 | 99 | field_goal | 1.55 |
| c65 | close | 2 | 2 | 6:05 | 9 | opponent's 10-yard line | your team trails by 10 points | try_for_first_down | 0.77 | 41.2 / 40.4 / - | 27 | 97 | field_goal | 0.77 |
| c66 | clear | 2 | 3 | 8:06 | 1 | opponent's 1-yard line | your team trails by 3 points | try_for_first_down | 5.27 | 63.6 / 58.3 / - | 62 | 99 | try_for_first_down | 0.00 |
| c67 | close | 2 | 1 | 6:40 | 4 | opponent's 21-yard line | your team trails by 7 points | field_goal | 0.07 | 30.2 / 30.3 / - | 45 | 86 | field_goal | 0.00 |
| c68 | clear | 3 | 1 | 4:35 | 26 | own 4-yard line | your team leads by 3 points | punt | 5.20 | 20.1 / 19.6 / 25.3 | 4 | 0 | punt | 0.00 |
| c69 | clear | 3 | 4 | 1:10 | 8 | own 33-yard line | your team leads by 3 points | punt | 7.61 | 66.0 / 44.8 / 73.7 | 33 | 0 | punt | 0.00 |
| c70 | clear | 2 | 1 | 9:25 | 1 | opponent's 1-yard line | tied | try_for_first_down | 6.03 | 65.9 / 59.9 / - | 62 | 99 | try_for_first_down | 0.00 |
| c71 | clear | 3 | 2 | 5:34 | 14 | own 27-yard line | your team leads by 4 points | punt | 6.79 | 53.1 / 47.3 / 59.9 | 18 | 0 | no_play | - |
| c72 | close | 3 | 1 | 10:24 | 9 | opponent's 36-yard line | tied | field_goal | 1.09 | 54.2 / 55.3 / 52.9 | 28 | 65 | field_goal | 0.00 |
| c73 | close | 3 | 1 | 11:16 | 4 | opponent's 41-yard line | tied | try_for_first_down | 1.08 | 81.7 / 79.8 / 80.6 | 47 | 46 | field_goal | 1.88 |
| c74 | close | 2 | 3 | 11:37 | 2 | opponent's 18-yard line | your team leads by 3 points | try_for_first_down | 1.14 | 56.6 / 55.4 / - | 55 | 94 | try_for_first_down | 0.00 |
| c75 | clear | 3 | 2 | 1:08 | 15 | own 30-yard line | your team leads by 3 points | punt | 8.58 | 40.0 / 34.7 / 48.6 | 15 | 0 | punt | 0.00 |
| c76 | close | 3 | 3 | 12:41 | 1 | own 37-yard line | your team trails by 10 points | try_for_first_down | 1.34 | 14.3 / 8.6 / 12.9 | 66 | 0 | try_for_first_down | 0.00 |
| c77 | clear | 2 | 2 | 0:03 | 6 | opponent's 30-yard line | your team leads by 1 point | field_goal | 5.56 | 65.1 / 70.6 / - | 43 | 75 | field_goal | 0.00 |
| c78 | clear | 3 | 2 | 9:50 | 17 | opponent's 31-yard line | tied | field_goal | 5.47 | 30.5 / 36.3 / 30.8 | 10 | 74 | field_goal | 0.00 |
| c79 | clear | 2 | 2 | 0:15 | 12 | opponent's 13-yard line | tied | field_goal | 7.33 | 72.8 / 80.1 / - | 15 | 96 | field_goal | 0.00 |
| c80 | clear | 2 | 2 | 1:48 | 1 | opponent's 1-yard line | your team trails by 7 points | try_for_first_down | 6.24 | 33.2 / 26.9 / - | 59 | 99 | try_for_first_down | 0.00 |
| c81 | clear | 2 | 4 | 3:03 | 7 | opponent's 16-yard line | your team trails by 3 points | field_goal | 6.77 | 38.5 / 45.3 / - | 31 | 93 | field_goal | 0.00 |
| c82 | close | 3 | 1 | 12:45 | 9 | own 46-yard line | tied | punt | 0.29 | 65.0 / 57.9 / 65.3 | 30 | 0 | punt | 0.00 |
| c83 | close | 2 | 1 | 11:08 | 6 | opponent's 17-yard line | tied | try_for_first_down | 0.79 | 37.1 / 36.3 / - | 36 | 92 | field_goal | 0.79 |
| c84 | clear | 3 | 2 | 3:58 | 1 | opponent's 46-yard line | your team trails by 6 points | try_for_first_down | 6.53 | 36.8 / 28.8 / 30.3 | 69 | 27 | try_for_first_down | 0.00 |
| c85 | clear | 2 | 2 | 0:30 | 17 | opponent's 17-yard line | your team trails by 10 points | field_goal | 5.47 | 21.5 / 26.9 / - | 8 | 92 | field_goal | 0.00 |
| c86 | clear | 2 | 4 | 0:50 | 1 | opponent's 24-yard line | your team trails by 5 points | try_for_first_down | 23.18 | 32.0 / 8.9 / - | 65 | 82 | no_play | - |
| c87 | clear | 3 | 2 | 5:11 | 17 | own 14-yard line | your team leads by 4 points | punt | 6.63 | 43.1 / 39.9 / 49.7 | 12 | 0 | punt | 0.00 |
| c88 | close | 3 | 3 | 13:26 | 4 | own 48-yard line | your team leads by 7 points | try_for_first_down | 0.51 | 68.5 / 59.7 / 68.0 | 46 | 4 | no_play | - |
| c89 | clear | 3 | 2 | 13:32 | 15 | own 29-yard line | your team leads by 4 points | punt | 5.01 | 61.4 / 57.0 / 66.4 | 15 | 0 | punt | 0.00 |
| c90 | clear | 2 | 4 | 2:00 | 14 | opponent's 14-yard line | tied | field_goal | 17.19 | 48.4 / 65.6 / - | 11 | 95 | field_goal | 0.00 |
| c91 | close | 3 | 4 | 10:02 | 5 | own 23-yard line | your team leads by 14 points | punt | 0.37 | 93.9 / 91.3 / 94.3 | 45 | 0 | punt | 0.00 |
| c92 | clear | 2 | 4 | 10:36 | 4 | opponent's 14-yard line | your team trails by 1 point | field_goal | 5.49 | 56.2 / 61.7 / - | 44 | 96 | field_goal | 0.00 |
| c93 | close | 3 | 1 | 12:59 | 1 | own 25-yard line | tied | try_for_first_down | 1.34 | 38.2 / 28.0 / 36.9 | 65 | 0 | punt | 1.34 |
| c94 | clear | 3 | 2 | 10:15 | 13 | own 10-yard line | your team leads by 3 points | punt | 5.18 | 55.2 / 51.6 / 60.4 | 19 | 0 | punt | 0.00 |
| c95 | clear | 2 | 1 | 4:28 | 1 | opponent's 1-yard line | tied | try_for_first_down | 6.76 | 34.6 / 27.8 / - | 59 | 99 | try_for_first_down | 0.00 |
| c96 | close | 3 | 1 | 7:52 | 12 | own 40-yard line | your team trails by 7 points | punt | 1.90 | 16.5 / 13.7 / 18.4 | 20 | 0 | punt | 0.00 |
| c97 | close | 3 | 3 | 4:14 | 6 | own 39-yard line | tied | punt | 0.91 | 56.5 / 46.7 / 57.5 | 41 | 0 | punt | 0.00 |
| c98 | close | 3 | 2 | 12:12 | 1 | own 39-yard line | your team trails by 10 points | try_for_first_down | 1.32 | 12.9 / 8.3 / 11.6 | 65 | 0 | try_for_first_down | 0.00 |
| c99 | clear | 3 | 4 | 3:49 | 2 | own 35-yard line | your team trails by 3 points | try_for_first_down | 5.11 | 25.9 / 11.6 / 20.8 | 56 | 0 | try_for_first_down | 0.00 |
| c100 | clear | 3 | 4 | 4:45 | 25 | own 12-yard line | your team leads by 8 points | punt | 5.59 | 81.5 / 79.3 / 87.1 | 5 | 0 | punt | 0.00 |
| c101 | close | 2 | 4 | 13:17 | 1 | opponent's 17-yard line | your team leads by 5 points | field_goal | 0.30 | 79.2 / 79.5 / - | 67 | 95 | try_for_first_down | 0.30 |
| c102 | clear | 2 | 1 | 0:27 | 1 | opponent's 1-yard line | tied | try_for_first_down | 5.70 | 68.1 / 62.4 / - | 60 | 99 | try_for_first_down | 0.00 |
| c103 | clear | 2 | 4 | 9:01 | 15 | opponent's 15-yard line | your team trails by 7 points | field_goal | 7.50 | 18.9 / 26.4 / - | 9 | 94 | field_goal | 0.00 |
| c104 | close | 3 | 1 | 1:02 | 7 | own 38-yard line | your team trails by 4 points | punt | 1.22 | 28.6 / 22.6 / 29.9 | 34 | 0 | punt | 0.00 |
| c105 | close | 3 | 1 | 4:44 | 7 | own 4-yard line | tied | punt | 0.84 | 69.2 / 62.3 / 70.0 | 45 | 0 | punt | 0.00 |
| c106 | close | 2 | 2 | 13:28 | 4 | opponent's 16-yard line | tied | field_goal | 0.52 | 64.4 / 64.9 / - | 44 | 95 | try_for_first_down | 0.52 |
| c107 | close | 3 | 1 | 5:31 | 8 | own 24-yard line | your team trails by 6 points | punt | 0.96 | 41.8 / 35.2 / 42.8 | 37 | 0 | punt | 0.00 |
| c108 | clear | 2 | 4 | 8:44 | 15 | opponent's 30-yard line | tied | field_goal | 8.84 | 45.4 / 54.2 / - | 14 | 75 | field_goal | 0.00 |
| c109 | clear | 3 | 3 | 9:41 | 12 | own 33-yard line | your team leads by 3 points | punt | 6.10 | 60.1 / 53.4 / 66.2 | 23 | 0 | punt | 0.00 |
| c110 | close | 3 | 4 | 15:00 | 7 | own 43-yard line | your team trails by 6 points | try_for_first_down | 1.61 | 20.3 / 13.0 / 18.7 | 39 | 0 | punt | 1.61 |
| c111 | close | 2 | 2 | 8:40 | 1 | opponent's 20-yard line | your team trails by 3 points | try_for_first_down | 0.93 | 32.6 / 31.7 / - | 65 | 92 | try_for_first_down | 0.00 |
| c112 | clear | 3 | 1 | 10:32 | 30 | own 18-yard line | tied | punt | 5.93 | 62.1 / 60.1 / 68.1 | 3 | 0 | punt | 0.00 |
| c113 | clear | 3 | 3 | 1:49 | 13 | own 35-yard line | your team leads by 3 points | punt | 6.17 | 47.2 / 40.1 / 53.4 | 19 | 0 | punt | 0.00 |
| c114 | clear | 2 | 1 | 2:56 | 1 | opponent's 21-yard line | tied | try_for_first_down | 5.63 | 64.6 / 58.9 / - | 67 | 86 | try_for_first_down | 0.00 |
| c115 | close | 2 | 2 | 6:01 | 7 | opponent's 7-yard line | your team leads by 7 points | try_for_first_down | 0.78 | 72.9 / 72.2 / - | 34 | 98 | field_goal | 0.78 |
| c116 | clear | 3 | 1 | 12:10 | 17 | own 33-yard line | tied | punt | 5.09 | 47.8 / 43.7 / 52.9 | 11 | 0 | punt | 0.00 |
| c117 | clear | 3 | 2 | 10:16 | 27 | own 27-yard line | tied | punt | 6.13 | 32.5 / 29.6 / 38.6 | 4 | 0 | punt | 0.00 |
| c118 | close | 2 | 3 | 9:00 | 3 | opponent's 25-yard line | your team trails by 8 points | try_for_first_down | 1.60 | 31.2 / 29.6 / - | 52 | 80 | field_goal | 1.60 |
| c119 | clear | 3 | 2 | 1:13 | 26 | own 15-yard line | your team trails by 5 points | punt | 5.44 | 25.6 / 23.3 / 31.0 | 4 | 0 | punt | 0.00 |
| c120 | close | 3 | 3 | 12:53 | 1 | own 40-yard line | your team leads by 7 points | try_for_first_down | 0.66 | 77.9 / 69.0 / 77.2 | 68 | 0 | try_for_first_down | 0.00 |
| c121 | close | 3 | 2 | 4:57 | 5 | own 26-yard line | your team trails by 7 points | try_for_first_down | 1.42 | 27.9 / 20.0 / 26.4 | 46 | 0 | punt | 1.42 |
| c122 | close | 2 | 1 | 3:43 | 4 | opponent's 13-yard line | your team trails by 3 points | field_goal | 0.73 | 22.1 / 22.8 / - | 37 | 96 | field_goal | 0.00 |
| c123 | close | 2 | 3 | 0:46 | 8 | opponent's 27-yard line | your team leads by 7 points | field_goal | 1.05 | 86.3 / 87.4 / - | 33 | 78 | field_goal | 0.00 |
| c124 | clear | 3 | 4 | 5:07 | 14 | own 33-yard line | your team leads by 7 points | punt | 6.08 | 79.8 / 73.8 / 85.9 | 18 | 0 | punt | 0.00 |
| c125 | clear | 3 | 2 | 13:56 | 12 | own 17-yard line | your team leads by 3 points | punt | 5.35 | 55.8 / 51.7 / 61.2 | 22 | 0 | punt | 0.00 |
| c126 | clear | 3 | 4 | 7:46 | 2 | own 49-yard line | tied | try_for_first_down | 5.40 | 58.7 / 45.4 / 53.3 | 56 | 8 | punt | 5.40 |
| c127 | clear | 3 | 3 | 1:22 | 14 | 50-yard line | your team leads by 7 points | punt | 6.66 | 60.8 / 58.2 / 67.4 | 15 | 12 | punt | 0.00 |
| c128 | close | 3 | 2 | 0:38 | 8 | own 46-yard line | your team trails by 6 points | try_for_first_down | 0.24 | 18.8 / 14.6 / 18.6 | 31 | 0 | no_play | - |
| c129 | clear | 2 | 2 | 1:20 | 13 | opponent's 19-yard line | your team trails by 7 points | field_goal | 5.25 | 32.7 / 38.0 / - | 15 | 93 | field_goal | 0.00 |
| c130 | clear | 2 | 4 | 11:38 | 16 | opponent's 16-yard line | your team leads by 4 points | field_goal | 5.85 | 82.3 / 88.1 / - | 12 | 93 | field_goal | 0.00 |
| c131 | close | 2 | 1 | 8:34 | 9 | opponent's 25-yard line | tied | try_for_first_down | 1.32 | 69.8 / 68.4 / - | 31 | 80 | field_goal | 1.32 |
| c132 | clear | 3 | 4 | 14:50 | 19 | own 32-yard line | tied | punt | 7.16 | 36.4 / 30.6 / 43.5 | 9 | 0 | punt | 0.00 |
| c133 | close | 2 | 4 | 6:43 | 5 | opponent's 11-yard line | your team leads by 2 points | field_goal | 0.55 | 81.7 / 82.2 / - | 37 | 98 | field_goal | 0.00 |
| c134 | close | 3 | 2 | 1:38 | 1 | own 19-yard line | tied | try_for_first_down | 1.64 | 57.8 / 46.2 / 56.2 | 68 | 0 | punt | 1.64 |
| c135 | close | 2 | 4 | 0:47 | 5 | opponent's 26-yard line | your team leads by 3 points | field_goal | 0.67 | 89.2 / 89.8 / - | 42 | 84 | field_goal | 0.00 |
| c136 | close | 2 | 4 | 12:08 | 7 | opponent's 24-yard line | your team trails by 7 points | field_goal | 0.65 | 28.6 / 29.2 / - | 37 | 88 | field_goal | 0.00 |
| c137 | clear | 2 | 4 | 9:31 | 9 | opponent's 9-yard line | your team leads by 3 points | field_goal | 7.65 | 54.9 / 62.5 / - | 22 | 98 | field_goal | 0.00 |
| c138 | close | 2 | 4 | 7:31 | 2 | opponent's 2-yard line | your team leads by 10 points | try_for_first_down | 1.29 | 94.4 / 93.1 / - | 44 | 99 | try_for_first_down | 0.00 |
| c139 | clear | 3 | 4 | 4:53 | 2 | own 11-yard line | your team trails by 3 points | try_for_first_down | 5.21 | 25.2 / 12.8 / 20.0 | 57 | 0 | no_play | - |
| c140 | close | 3 | 2 | 9:42 | 11 | own 43-yard line | your team trails by 7 points | punt | 1.27 | 12.0 / 9.9 / 13.2 | 21 | 0 | punt | 0.00 |
| c141 | close | 3 | 1 | 10:59 | 5 | own 16-yard line | tied | punt | 1.09 | 36.8 / 29.8 / 37.9 | 41 | 0 | punt | 0.00 |
| c142 | close | 3 | 3 | 1:08 | 6 | own 27-yard line | your team trails by 13 points | try_for_first_down | 0.82 | 6.1 / 3.5 / 5.3 | 46 | 0 | punt | 0.82 |
| c143 | clear | 2 | 4 | 4:39 | 6 | opponent's 18-yard line | tied | field_goal | 6.50 | 46.9 / 53.4 / - | 34 | 91 | field_goal | 0.00 |
| c144 | clear | 2 | 4 | 5:10 | 1 | opponent's 1-yard line | tied | try_for_first_down | 5.79 | 75.7 / 70.0 / - | 60 | 99 | field_goal | 5.79 |
| c145 | clear | 3 | 3 | 1:23 | 20 | own 10-yard line | your team leads by 5 points | punt | 8.17 | 58.7 / 54.3 / 66.8 | 8 | 0 | punt | 0.00 |
| c146 | clear | 2 | 4 | 2:18 | 15 | opponent's 15-yard line | tied | field_goal | 16.25 | 43.3 / 59.5 / - | 8 | 94 | field_goal | 0.00 |
| c147 | clear | 3 | 1 | 3:24 | 15 | own 13-yard line | tied | punt | 5.24 | 48.5 / 44.3 / 53.7 | 17 | 0 | punt | 0.00 |
| c148 | close | 3 | 4 | 12:48 | 2 | opponent's 39-yard line | your team leads by 13 points | try_for_first_down | 0.33 | 92.1 / 91.6 / 91.8 | 53 | 54 | no_play | - |
| c149 | clear | 2 | 4 | 8:48 | 14 | opponent's 18-yard line | your team trails by 3 points | field_goal | 8.19 | 28.8 / 37.0 / - | 16 | 91 | field_goal | 0.00 |
| c150 | clear | 2 | 4 | 2:00 | 3 | opponent's 17-yard line | your team trails by 6 points | try_for_first_down | 7.61 | 17.7 / 10.1 / - | 49 | 92 | try_for_first_down | 0.00 |
| c151 | close | 3 | 1 | 5:08 | 6 | opponent's 34-yard line | your team trails by 7 points | field_goal | 0.82 | 36.7 / 37.5 / 32.9 | 44 | 73 | field_goal | 0.00 |
| c152 | clear | 3 | 3 | 8:43 | 20 | own 25-yard line | your team leads by 3 points | punt | 8.52 | 33.0 / 29.6 / 41.5 | 7 | 0 | punt | 0.00 |
| c153 | close | 3 | 1 | 7:16 | 15 | own 30-yard line | your team trails by 7 points | punt | 1.97 | 15.5 / 12.8 / 17.4 | 18 | 0 | punt | 0.00 |
| c154 | close | 2 | 4 | 14:34 | 5 | opponent's 25-yard line | your team trails by 5 points | try_for_first_down | 1.92 | 31.4 / 29.5 / - | 47 | 86 | try_for_first_down | 0.00 |
| c155 | clear | 2 | 2 | 0:02 | 6 | opponent's 12-yard line | your team leads by 7 points | field_goal | 6.85 | 74.4 / 81.2 / - | 35 | 96 | field_goal | 0.00 |
| c156 | close | 2 | 2 | 0:23 | 6 | opponent's 20-yard line | your team trails by 7 points | field_goal | 0.93 | 26.0 / 27.0 / - | 44 | 92 | field_goal | 0.00 |
| c157 | clear | 3 | 2 | 6:24 | 14 | own 33-yard line | your team trails by 1 point | punt | 5.33 | 33.0 / 28.0 / 38.3 | 16 | 0 | punt | 0.00 |
| c158 | close | 3 | 1 | 8:42 | 10 | own 29-yard line | your team trails by 7 points | punt | 0.78 | 23.1 / 18.3 / 23.9 | 32 | 0 | punt | 0.00 |
| c159 | clear | 2 | 1 | 10:12 | 1 | opponent's 1-yard line | tied | try_for_first_down | 8.84 | 65.7 / 56.9 / - | 63 | 99 | try_for_first_down | 0.00 |
| c160 | clear | 2 | 4 | 0:56 | 10 | opponent's 21-yard line | your team trails by 5 points | try_for_first_down | 14.51 | 14.5 / 0.0 / - | 29 | 86 | try_for_first_down | 0.00 |
| c161 | close | 3 | 2 | 15:00 | 3 | opponent's 38-yard line | tied | try_for_first_down | 1.22 | 46.7 / 45.5 / 44.6 | 48 | 58 | try_for_first_down | 0.00 |
| c162 | close | 3 | 2 | 0:39 | 10 | 50-yard line | your team leads by 10 points | punt | 1.21 | 83.4 / 81.8 / 84.6 | 29 | 12 | punt | 0.00 |
| c163 | close | 2 | 3 | 3:48 | 6 | opponent's 16-yard line | your team trails by 10 points | field_goal | 0.88 | 8.3 / 9.2 / - | 29 | 93 | field_goal | 0.00 |
| c164 | close | 3 | 3 | 11:24 | 1 | own 16-yard line | your team trails by 9 points | try_for_first_down | 1.87 | 15.2 / 9.3 / 13.3 | 66 | 0 | punt | 1.87 |
| c165 | clear | 3 | 4 | 0:34 | 4 | own 49-yard line | tied | try_for_first_down | 8.42 | 43.6 / 25.0 / 35.2 | 48 | 8 | punt | 8.42 |
| c166 | clear | 2 | 4 | 6:40 | 5 | opponent's 5-yard line | your team trails by 4 points | try_for_first_down | 7.82 | 47.9 / 40.1 / - | 34 | 99 | try_for_first_down | 0.00 |
| c167 | close | 2 | 3 | 1:11 | 5 | opponent's 7-yard line | your team trails by 12 points | field_goal | 0.19 | 12.5 / 12.7 / - | 36 | 98 | try_for_first_down | 0.19 |
| c168 | clear | 3 | 3 | 11:36 | 28 | own 14-yard line | your team leads by 4 points | punt | 7.10 | 35.3 / 33.1 / 42.4 | 3 | 0 | no_play | - |
| c169 | clear | 2 | 2 | 0:03 | 6 | opponent's 26-yard line | tied | field_goal | 8.07 | 29.0 / 37.1 / - | 36 | 84 | field_goal | 0.00 |
| c170 | close | 2 | 4 | 9:04 | 4 | opponent's 13-yard line | your team trails by 6 points | try_for_first_down | 1.09 | 20.0 / 18.9 / - | 37 | 96 | no_play | - |
| c171 | close | 3 | 1 | 3:25 | 6 | own 40-yard line | your team trails by 3 points | try_for_first_down | 0.58 | 45.4 / 36.0 / 44.8 | 44 | 0 | punt | 0.58 |
| c172 | close | 2 | 4 | 14:09 | 4 | opponent's 25-yard line | your team leads by 3 points | field_goal | 0.59 | 74.5 / 75.1 / - | 47 | 80 | field_goal | 0.00 |
| c173 | clear | 3 | 3 | 7:26 | 15 | own 21-yard line | your team leads by 6 points | punt | 7.15 | 53.7 / 48.9 / 60.8 | 16 | 0 | punt | 0.00 |
| c174 | close | 2 | 4 | 1:23 | 1 | opponent's 1-yard line | tied | try_for_first_down | 1.99 | 75.1 / 73.1 / - | 62 | 99 | field_goal | 1.99 |
| c175 | close | 2 | 2 | 9:12 | 6 | opponent's 17-yard line | your team trails by 7 points | field_goal | 0.61 | 30.2 / 30.8 / - | 38 | 92 | field_goal | 0.00 |
| c176 | clear | 3 | 3 | 7:40 | 22 | own 24-yard line | your team leads by 1 point | punt | 7.79 | 39.2 / 36.1 / 47.0 | 6 | 0 | punt | 0.00 |
| c177 | close | 3 | 4 | 9:40 | 2 | opponent's 43-yard line | your team leads by 6 points | try_for_first_down | 0.94 | 84.0 / 79.9 / 83.1 | 60 | 39 | try_for_first_down | 0.00 |
| c178 | close | 2 | 2 | 0:23 | 1 | opponent's 21-yard line | tied | try_for_first_down | 0.15 | 68.4 / 68.3 / - | 67 | 86 | field_goal | 0.15 |
| c179 | close | 2 | 1 | 6:14 | 6 | opponent's 22-yard line | tied | field_goal | 1.39 | 35.6 / 37.0 / - | 34 | 85 | field_goal | 0.00 |
| c180 | clear | 2 | 3 | 0:18 | 16 | opponent's 20-yard line | your team leads by 3 points | field_goal | 5.68 | 71.2 / 76.9 / - | 14 | 92 | field_goal | 0.00 |
| c181 | clear | 3 | 4 | 11:38 | 1 | opponent's 45-yard line | your team trails by 7 points | try_for_first_down | 7.45 | 26.7 / 19.2 / 19.1 | 69 | 31 | try_for_first_down | 0.00 |
| c182 | clear | 2 | 4 | 7:34 | 9 | opponent's 27-yard line | your team trails by 2 points | field_goal | 8.31 | 31.7 / 40.1 / - | 27 | 78 | field_goal | 0.00 |
| c183 | clear | 2 | 4 | 11:45 | 6 | opponent's 19-yard line | your team trails by 1 point | field_goal | 7.61 | 55.0 / 62.6 / - | 35 | 89 | field_goal | 0.00 |
| c184 | clear | 3 | 4 | 3:31 | 20 | own 18-yard line | your team leads by 3 points | punt | 14.36 | 46.0 / 39.3 / 60.4 | 8 | 0 | punt | 0.00 |
| c185 | clear | 2 | 2 | 0:03 | 10 | opponent's 29-yard line | tied | field_goal | 8.61 | 54.2 / 62.8 / - | 27 | 79 | field_goal | 0.00 |
| c186 | clear | 3 | 2 | 0:31 | 10 | own 28-yard line | your team leads by 4 points | punt | 5.68 | 51.0 / 43.4 / 56.6 | 28 | 0 | punt | 0.00 |
| c187 | close | 2 | 4 | 4:05 | 5 | opponent's 10-yard line | your team trails by 13 points | try_for_first_down | 1.14 | 5.7 / 4.6 / - | 44 | 97 | try_for_first_down | 0.00 |
| c188 | close | 2 | 3 | 11:31 | 4 | opponent's 8-yard line | your team trails by 9 points | try_for_first_down | 1.62 | 23.8 / 22.2 / - | 50 | 98 | field_goal | 1.62 |
| c189 | close | 2 | 3 | 2:02 | 11 | opponent's 17-yard line | your team leads by 13 points | field_goal | 0.73 | 91.3 / 92.0 / - | 21 | 92 | field_goal | 0.00 |
| c190 | close | 3 | 2 | 8:36 | 3 | own 36-yard line | your team trails by 7 points | try_for_first_down | 0.73 | 15.9 / 10.9 / 15.1 | 55 | 0 | punt | 0.73 |
| c191 | clear | 2 | 2 | 1:47 | 2 | opponent's 9-yard line | your team trails by 4 points | try_for_first_down | 7.66 | 66.1 / 58.4 / - | 57 | 98 | try_for_first_down | 0.00 |
| c192 | close | 2 | 1 | 4:06 | 4 | opponent's 27-yard line | tied | try_for_first_down | 1.22 | 81.4 / 80.2 / - | 46 | 78 | field_goal | 1.22 |
| c193 | close | 3 | 2 | 15:00 | 4 | opponent's 37-yard line | your team leads by 3 points | try_for_first_down | 0.77 | 65.1 / 64.4 / 62.9 | 52 | 62 | try_for_first_down | 0.00 |
| c194 | close | 2 | 2 | 0:29 | 5 | opponent's 6-yard line | your team trails by 14 points | try_for_first_down | 1.47 | 7.9 / 6.4 / - | 38 | 99 | field_goal | 1.47 |
| c195 | clear | 3 | 4 | 7:10 | 11 | own 25-yard line | your team leads by 3 points | punt | 8.36 | 51.1 / 41.9 / 59.5 | 23 | 0 | punt | 0.00 |
| c196 | close | 3 | 2 | 12:08 | 7 | own 13-yard line | your team trails by 3 points | punt | 1.40 | 26.7 / 22.2 / 28.1 | 34 | 0 | punt | 0.00 |
| c197 | close | 2 | 1 | 9:14 | 5 | opponent's 16-yard line | tied | field_goal | 0.71 | 78.3 / 79.0 / - | 39 | 93 | field_goal | 0.00 |
| c198 | close | 3 | 1 | 14:04 | 7 | own 26-yard line | tied | punt | 0.96 | 20.8 / 15.6 / 21.7 | 38 | 0 | punt | 0.00 |
| c199 | close | 2 | 1 | 10:26 | 8 | opponent's 8-yard line | tied | try_for_first_down | 1.07 | 43.1 / 42.0 / - | 35 | 98 | field_goal | 1.07 |
| c200 | clear | 3 | 2 | 13:59 | 10 | own 20-yard line | your team leads by 1 point | punt | 5.31 | 40.4 / 34.5 / 45.7 | 26 | 0 | punt | 0.00 |
