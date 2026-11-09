# The 50 NFL fourth-down cases: review table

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
