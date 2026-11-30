# The 149 NFL fourth-down cases: review table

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
| x01 | clear | 3 | 2 | 0:03 | 17 | opponent's 33-yard line | your team trails by 8 points | field_goal | 5.81 | 13.5 / 19.3 / 13.1 | 11 | 74 | field_goal | 0.00 |
| x02 | clear | 3 | 4 | 4:08 | 12 | own 33-yard line | your team leads by 6 points | punt | 8.03 | 70.5 / 60.3 / 78.5 | 23 | 0 | punt | 0.00 |
| x03 | between | 2 | 2 | 4:19 | 10 | opponent's 10-yard line | tied | field_goal | 4.11 | 49.8 / 54.0 / - | 24 | 97 | field_goal | 0.00 |
| x04 | between | 3 | 2 | 3:01 | 10 | own 16-yard line | your team leads by 6 points | punt | 2.87 | 64.6 / 58.9 / 67.5 | 27 | 0 | punt | 0.00 |
| x05 | clear | 3 | 4 | 7:40 | 5 | own 45-yard line | your team trails by 4 points | try_for_first_down | 6.77 | 33.9 / 18.2 / 27.1 | 51 | 0 | punt | 6.77 |
| x06 | between | 3 | 3 | 8:45 | 18 | own 34-yard line | your team trails by 3 points | punt | 4.87 | 39.7 / 34.7 / 44.6 | 12 | 0 | punt | 0.00 |
| x07 | clear | 3 | 2 | 0:02 | 1 | opponent's 36-yard line | your team leads by 7 points | field_goal | 6.76 | 69.9 / 76.6 / 69.6 | 73 | 70 | field_goal | 0.00 |
| x08 | between | 3 | 4 | 3:23 | 8 | opponent's 44-yard line | your team trails by 6 points | try_for_first_down | 4.99 | 26.6 / 21.6 / 18.2 | 40 | 45 | try_for_first_down | 0.00 |
| x09 | between | 2 | 1 | 13:01 | 2 | opponent's 13-yard line | tied | try_for_first_down | 4.94 | 40.2 / 35.3 / - | 53 | 96 | field_goal | 4.94 |
| x10 | between | 3 | 4 | 7:53 | 10 | own 30-yard line | your team leads by 6 points | punt | 2.12 | 82.4 / 75.5 / 84.5 | 31 | 0 | punt | 0.00 |
| x11 | close | 2 | 1 | 1:23 | 6 | opponent's 25-yard line | your team trails by 7 points | field_goal | 0.65 | 37.9 / 38.5 / - | 41 | 80 | field_goal | 0.00 |
| x12 | close | 2 | 1 | 10:57 | 6 | opponent's 28-yard line | tied | try_for_first_down | 0.75 | 15.7 / 15.0 / - | 35 | 77 | field_goal | 0.75 |
| x13 | close | 2 | 3 | 9:54 | 6 | opponent's 20-yard line | your team trails by 11 points | field_goal | 0.36 | 14.6 / 14.9 / - | 41 | 88 | field_goal | 0.00 |
| x14 | between | 2 | 1 | 6:17 | 2 | opponent's 2-yard line | tied | try_for_first_down | 2.50 | 50.6 / 48.1 / - | 47 | 99 | field_goal | 2.50 |
| x15 | clear | 3 | 4 | 6:13 | 16 | 50-yard line | your team leads by 3 points | punt | 9.02 | 58.3 / 54.6 / 67.3 | 13 | 12 | punt | 0.00 |
| x16 | clear | 3 | 3 | 7:57 | 13 | own 25-yard line | your team leads by 6 points | punt | 6.94 | 56.3 / 50.8 / 63.2 | 19 | 0 | punt | 0.00 |
| x17 | between | 2 | 2 | 9:46 | 6 | opponent's 16-yard line | your team leads by 7 points | field_goal | 2.91 | 63.4 / 66.3 / - | 36 | 93 | field_goal | 0.00 |
| x18 | clear | 3 | 1 | 12:07 | 1 | opponent's 39-yard line | tied | try_for_first_down | 5.37 | 47.7 / 42.3 / 41.5 | 66 | 54 | try_for_first_down | 0.00 |
| x19 | between | 3 | 3 | 3:30 | 1 | own 49-yard line | your team trails by 13 points | try_for_first_down | 4.70 | 16.2 / 9.7 / 11.5 | 68 | 8 | no_play | - |
| x20 | clear | 3 | 4 | 3:07 | 9 | own 41-yard line | your team leads by 3 points | punt | 7.67 | 59.5 / 46.4 / 67.2 | 28 | 0 | punt | 0.00 |
| x21 | close | 3 | 1 | 9:27 | 15 | opponent's 41-yard line | tied | field_goal | 0.66 | 20.9 / 22.0 / 21.3 | 15 | 46 | punt | 0.66 |
| x22 | close | 2 | 4 | 8:38 | 3 | opponent's 27-yard line | your team trails by 10 points | try_for_first_down | 1.36 | 10.6 / 9.2 / - | 48 | 78 | field_goal | 1.36 |
| x23 | close | 2 | 2 | 7:15 | 3 | opponent's 30-yard line | your team trails by 10 points | try_for_first_down | 0.72 | 33.3 / 32.6 / - | 49 | 75 | field_goal | 0.72 |
| x24 | between | 3 | 4 | 5:40 | 5 | own 37-yard line | your team trails by 8 points | try_for_first_down | 3.12 | 12.0 / 5.3 / 8.9 | 43 | 0 | punt | 3.12 |
| x25 | clear | 3 | 4 | 6:54 | 1 | own 26-yard line | your team leads by 3 points | try_for_first_down | 7.15 | 58.2 / 35.4 / 51.1 | 65 | 0 | punt | 7.15 |
| x26 | close | 3 | 4 | 9:17 | 4 | own 35-yard line | your team leads by 5 points | punt | 1.44 | 69.3 / 54.1 / 70.8 | 49 | 0 | punt | 0.00 |
| x27 | close | 2 | 3 | 8:40 | 11 | opponent's 25-yard line | your team trails by 13 points | field_goal | 1.83 | 16.6 / 18.4 / - | 27 | 80 | field_goal | 0.00 |
| x28 | close | 3 | 2 | 0:38 | 13 | own 41-yard line | your team trails by 6 points | punt | 1.26 | 17.1 / 14.3 / 18.4 | 17 | 0 | punt | 0.00 |
| x29 | clear | 3 | 2 | 9:10 | 1 | opponent's 44-yard line | your team trails by 4 points | try_for_first_down | 5.63 | 56.2 / 50.5 / 50.2 | 69 | 35 | try_for_first_down | 0.00 |
| x30 | between | 2 | 3 | 12:10 | 1 | opponent's 29-yard line | your team trails by 14 points | try_for_first_down | 3.22 | 20.6 / 17.4 / - | 68 | 76 | try_for_first_down | 0.00 |
| x31 | between | 2 | 1 | 0:40 | 1 | opponent's 1-yard line | tied | try_for_first_down | 3.67 | 46.1 / 42.4 / - | 58 | 99 | try_for_first_down | 0.00 |
| x32 | between | 2 | 1 | 2:12 | 12 | opponent's 22-yard line | your team trails by 3 points | field_goal | 2.48 | 55.8 / 58.3 / - | 19 | 85 | field_goal | 0.00 |
| x33 | between | 3 | 4 | 13:04 | 24 | own 13-yard line | your team trails by 7 points | punt | 2.35 | 8.8 / 7.6 / 11.1 | 5 | 0 | punt | 0.00 |
| x34 | between | 3 | 2 | 7:08 | 14 | own 47-yard line | your team leads by 3 points | punt | 4.20 | 41.3 / 36.4 / 45.5 | 16 | 0 | punt | 0.00 |
| x35 | between | 2 | 2 | 0:03 | 11 | opponent's 19-yard line | your team trails by 7 points | field_goal | 4.50 | 9.2 / 13.7 / - | 16 | 89 | field_goal | 0.00 |
| x36 | clear | 3 | 4 | 1:20 | 1 | 50-yard line | tied | try_for_first_down | 15.00 | 57.4 / 32.0 / 42.4 | 66 | 12 | try_for_first_down | 0.00 |
| x37 | between | 2 | 2 | 2:30 | 12 | opponent's 16-yard line | your team leads by 7 points | field_goal | 2.67 | 66.5 / 69.2 / - | 16 | 93 | field_goal | 0.00 |
| x38 | between | 2 | 3 | 0:48 | 3 | opponent's 17-yard line | your team leads by 5 points | field_goal | 2.63 | 85.6 / 88.2 / - | 47 | 92 | field_goal | 0.00 |
| x39 | between | 2 | 2 | 10:19 | 10 | opponent's 23-yard line | your team trails by 4 points | field_goal | 3.99 | 31.3 / 35.3 / - | 21 | 83 | field_goal | 0.00 |
| x40 | between | 3 | 2 | 8:23 | 10 | opponent's 31-yard line | tied | field_goal | 4.26 | 37.8 / 42.0 / 36.0 | 25 | 74 | field_goal | 0.00 |
| x41 | clear | 3 | 1 | 4:29 | 1 | opponent's 34-yard line | tied | try_for_first_down | 5.48 | 65.3 / 59.9 / 58.5 | 68 | 73 | try_for_first_down | 0.00 |
| x42 | close | 3 | 3 | 13:22 | 10 | own 33-yard line | your team leads by 11 points | punt | 0.62 | 91.1 / 88.1 / 91.7 | 31 | 0 | punt | 0.00 |
| x43 | clear | 3 | 2 | 12:16 | 22 | own 38-yard line | your team leads by 4 points | punt | 5.44 | 40.9 / 37.0 / 46.3 | 5 | 0 | punt | 0.00 |
| x44 | clear | 3 | 4 | 5:41 | 1 | opponent's 44-yard line | tied | try_for_first_down | 10.21 | 46.1 / 35.9 / 34.9 | 66 | 35 | try_for_first_down | 0.00 |
| x45 | close | 3 | 1 | 6:21 | 3 | own 18-yard line | your team leads by 7 points | try_for_first_down | 0.68 | 45.5 / 36.0 / 44.8 | 48 | 0 | punt | 0.68 |
| x46 | close | 3 | 3 | 7:31 | 2 | opponent's 41-yard line | your team leads by 14 points | try_for_first_down | 0.58 | 94.7 / 93.5 / 94.1 | 62 | 61 | no_play | - |
| x47 | close | 2 | 2 | 14:55 | 8 | opponent's 10-yard line | your team trails by 7 points | try_for_first_down | 1.18 | 51.6 / 50.4 / - | 30 | 98 | field_goal | 1.18 |
| x48 | between | 3 | 1 | 6:24 | 12 | own 10-yard line | your team leads by 7 points | punt | 2.57 | 74.3 / 70.6 / 76.9 | 22 | 0 | punt | 0.00 |
| x49 | close | 2 | 1 | 10:30 | 3 | opponent's 3-yard line | tied | try_for_first_down | 1.26 | 44.0 / 42.7 / - | 36 | 99 | field_goal | 1.26 |
| x50 | close | 3 | 2 | 0:42 | 2 | own 31-yard line | tied | punt | 0.13 | 59.4 / 47.7 / 59.5 | 58 | 0 | punt | 0.00 |
| x51 | clear | 3 | 2 | 1:17 | 10 | own 35-yard line | your team leads by 3 points | punt | 7.07 | 42.8 / 36.2 / 49.9 | 25 | 0 | no_play | - |
| x52 | close | 3 | 4 | 14:49 | 14 | opponent's 43-yard line | your team trails by 10 points | try_for_first_down | 0.36 | 18.7 / 18.4 / 17.9 | 21 | 39 | no_play | - |
| x53 | close | 2 | 2 | 13:08 | 2 | opponent's 13-yard line | your team trails by 10 points | try_for_first_down | 1.36 | 14.8 / 13.4 / - | 55 | 96 | try_for_first_down | 0.00 |
| x54 | between | 2 | 4 | 10:01 | 2 | opponent's 13-yard line | tied | field_goal | 2.61 | 71.0 / 73.6 / - | 53 | 96 | field_goal | 0.00 |
| x55 | close | 2 | 2 | 1:49 | 4 | opponent's 14-yard line | your team leads by 4 points | field_goal | 0.67 | 85.7 / 86.4 / - | 43 | 95 | field_goal | 0.00 |
| x56 | clear | 3 | 4 | 1:34 | 4 | own 32-yard line | your team trails by 3 points | try_for_first_down | 10.14 | 19.4 / 4.1 / 9.3 | 50 | 0 | try_for_first_down | 0.00 |
| x57 | clear | 3 | 4 | 4:53 | 1 | own 24-yard line | tied | try_for_first_down | 8.14 | 54.0 / 31.1 / 45.9 | 74 | 0 | try_for_first_down | 0.00 |
| x58 | between | 2 | 2 | 7:03 | 2 | opponent's 2-yard line | your team trails by 7 points | try_for_first_down | 4.05 | 38.9 / 34.8 / - | 47 | 99 | field_goal | 4.05 |
| x59 | close | 2 | 1 | 7:10 | 7 | opponent's 21-yard line | your team trails by 7 points | field_goal | 1.49 | 29.7 / 31.2 / - | 38 | 91 | field_goal | 0.00 |
| x60 | clear | 3 | 3 | 12:01 | 1 | opponent's 48-yard line | your team trails by 3 points | try_for_first_down | 6.08 | 58.0 / 48.4 / 51.9 | 72 | 19 | try_for_first_down | 0.00 |
| x61 | between | 2 | 3 | 4:27 | 10 | opponent's 16-yard line | your team leads by 3 points | field_goal | 3.42 | 71.8 / 75.2 / - | 22 | 95 | field_goal | 0.00 |
| x62 | between | 3 | 1 | 6:09 | 9 | own 30-yard line | your team leads by 7 points | punt | 2.15 | 42.3 / 35.2 / 44.5 | 31 | 0 | punt | 0.00 |
| x63 | between | 2 | 4 | 8:11 | 19 | opponent's 21-yard line | your team trails by 6 points | field_goal | 4.26 | 23.1 / 27.4 / - | 9 | 86 | field_goal | 0.00 |
| x64 | clear | 3 | 2 | 6:32 | 21 | own 24-yard line | tied | punt | 5.55 | 57.3 / 54.8 / 62.9 | 7 | 0 | punt | 0.00 |
| x65 | clear | 3 | 2 | 4:54 | 1 | opponent's 46-yard line | your team trails by 7 points | try_for_first_down | 6.93 | 35.8 / 27.7 / 28.8 | 69 | 27 | no_play | - |
| x66 | between | 3 | 3 | 1:26 | 10 | own 13-yard line | tied | punt | 3.24 | 30.8 / 24.6 / 34.0 | 26 | 0 | punt | 0.00 |
| x67 | between | 3 | 3 | 10:30 | 7 | own 37-yard line | your team leads by 7 points | punt | 2.54 | 74.8 / 67.3 / 77.3 | 37 | 0 | punt | 0.00 |
| x68 | close | 2 | 3 | 10:07 | 9 | opponent's 22-yard line | your team trails by 14 points | field_goal | 1.25 | 16.1 / 17.4 / - | 26 | 85 | field_goal | 0.00 |
| x69 | close | 3 | 1 | 9:38 | 6 | own 36-yard line | tied | punt | 1.84 | 56.5 / 48.3 / 58.3 | 44 | 0 | punt | 0.00 |
| x70 | clear | 3 | 4 | 2:08 | 2 | own 46-yard line | tied | try_for_first_down | 11.99 | 53.3 / 26.8 / 41.3 | 54 | 0 | no_play | - |
| x71 | close | 3 | 3 | 9:12 | 6 | own 42-yard line | your team trails by 7 points | try_for_first_down | 0.15 | 17.0 / 12.3 / 16.8 | 37 | 0 | punt | 0.15 |
| x72 | between | 3 | 4 | 13:04 | 18 | own 19-yard line | your team trails by 7 points | punt | 2.13 | 9.6 / 7.8 / 11.7 | 10 | 0 | no_play | - |
| x73 | between | 2 | 2 | 0:32 | 10 | opponent's 29-yard line | tied | field_goal | 4.08 | 40.7 / 44.8 / - | 29 | 76 | field_goal | 0.00 |
| x74 | clear | 3 | 3 | 6:31 | 21 | own 18-yard line | your team leads by 3 points | punt | 7.02 | 58.7 / 55.4 / 65.7 | 7 | 0 | punt | 0.00 |
| x75 | close | 3 | 1 | 8:15 | 3 | own 26-yard line | your team trails by 7 points | try_for_first_down | 1.13 | 24.0 / 17.7 / 22.9 | 55 | 0 | punt | 1.13 |
| x76 | close | 2 | 2 | 4:55 | 4 | opponent's 8-yard line | your team leads by 7 points | try_for_first_down | 0.86 | 88.7 / 87.8 / - | 52 | 98 | try_for_first_down | 0.00 |
| x77 | close | 2 | 3 | 10:38 | 3 | opponent's 28-yard line | your team trails by 14 points | try_for_first_down | 1.05 | 10.7 / 9.7 / - | 54 | 81 | try_for_first_down | 0.00 |
| x78 | between | 2 | 1 | 1:46 | 1 | opponent's 2-yard line | tied | try_for_first_down | 4.08 | 50.7 / 46.6 / - | 58 | 99 | try_for_first_down | 0.00 |
| x79 | close | 2 | 1 | 5:42 | 3 | opponent's 11-yard line | your team leads by 4 points | field_goal | 0.23 | 83.0 / 83.3 / - | 48 | 97 | try_for_first_down | 0.23 |
| x80 | between | 3 | 1 | 3:18 | 1 | own 44-yard line | your team trails by 3 points | try_for_first_down | 2.46 | 30.4 / 21.6 / 28.0 | 66 | 0 | no_play | - |
| x81 | close | 3 | 2 | 14:55 | 5 | own 31-yard line | tied | punt | 1.32 | 50.5 / 41.9 / 51.8 | 44 | 0 | punt | 0.00 |
| x82 | clear | 3 | 3 | 13:19 | 20 | own 24-yard line | your team trails by 3 points | punt | 5.55 | 21.9 / 19.3 / 27.4 | 8 | 0 | punt | 0.00 |
| x83 | clear | 3 | 3 | 11:09 | 13 | own 26-yard line | your team leads by 4 points | punt | 6.81 | 45.5 / 39.7 / 52.3 | 19 | 0 | punt | 0.00 |
| x84 | clear | 3 | 3 | 7:33 | 1 | opponent's 40-yard line | your team trails by 7 points | try_for_first_down | 7.83 | 36.8 / 29.0 / 27.2 | 70 | 66 | field_goal | 7.83 |
| x85 | close | 3 | 2 | 8:28 | 3 | opponent's 49-yard line | your team leads by 9 points | try_for_first_down | 0.68 | 78.8 / 73.3 / 78.1 | 53 | 20 | punt | 0.68 |
| x86 | close | 3 | 3 | 5:33 | 4 | opponent's 43-yard line | your team trails by 13 points | field_goal | 0.29 | 7.3 / 7.5 / 6.1 | 45 | 39 | try_for_first_down | 0.29 |
| x87 | clear | 3 | 1 | 2:46 | 18 | own 7-yard line | your team leads by 6 points | punt | 5.02 | 61.9 / 59.7 / 66.9 | 9 | 0 | punt | 0.00 |
| x88 | close | 2 | 1 | 7:57 | 14 | opponent's 29-yard line | tied | field_goal | 1.08 | 77.3 / 78.4 / - | 18 | 79 | field_goal | 0.00 |
| x89 | between | 2 | 4 | 4:58 | 2 | opponent's 30-yard line | your team trails by 1 point | field_goal | 2.12 | 43.3 / 45.4 / - | 57 | 78 | field_goal | 0.00 |
| x90 | clear | 3 | 4 | 0:54 | 10 | 50-yard line | your team trails by 3 points | try_for_first_down | 7.92 | 15.0 / 7.1 / 0.5 | 29 | 12 | try_for_first_down | 0.00 |
| x91 | close | 2 | 1 | 7:40 | 3 | opponent's 29-yard line | tied | try_for_first_down | 1.46 | 35.1 / 33.7 / - | 51 | 76 | try_for_first_down | 0.00 |
| x92 | clear | 3 | 2 | 0:03 | 7 | opponent's 36-yard line | your team trails by 4 points | field_goal | 6.44 | 37.1 / 43.5 / 36.8 | 36 | 70 | field_goal | 0.00 |
| x93 | close | 3 | 1 | 14:02 | 6 | own 39-yard line | tied | punt | 0.98 | 33.0 / 25.6 / 33.9 | 40 | 0 | punt | 0.00 |
| x94 | close | 2 | 2 | 6:42 | 9 | opponent's 29-yard line | your team trails by 4 points | field_goal | 0.13 | 52.8 / 52.9 / - | 30 | 79 | field_goal | 0.00 |
| x95 | clear | 3 | 1 | 12:57 | 24 | own 16-yard line | tied | punt | 6.09 | 28.9 / 27.0 / 35.0 | 5 | 0 | punt | 0.00 |
| x96 | clear | 3 | 4 | 13:16 | 18 | own 10-yard line | your team leads by 7 points | punt | 8.09 | 59.3 / 54.7 / 67.4 | 10 | 0 | punt | 0.00 |
| x97 | clear | 3 | 4 | 6:08 | 1 | opponent's 35-yard line | your team leads by 1 point | try_for_first_down | 6.65 | 73.7 / 67.0 / 63.1 | 68 | 67 | try_for_first_down | 0.00 |
| x98 | close | 3 | 1 | 4:00 | 10 | opponent's 42-yard line | your team trails by 3 points | punt | 0.23 | 30.0 / 30.0 / 30.2 | 25 | 42 | punt | 0.00 |
| x99 | clear | 3 | 4 | 12:18 | 38 | own 27-yard line | your team trails by 4 points | punt | 5.43 | 16.4 / 14.6 / 21.9 | 1 | 0 | punt | 0.00 |
| x100 | between | 3 | 2 | 12:38 | 7 | own 39-yard line | your team leads by 7 points | punt | 2.92 | 59.4 / 52.3 / 62.3 | 39 | 0 | punt | 0.00 |
| x101 | close | 3 | 2 | 9:22 | 11 | own 14-yard line | your team trails by 8 points | punt | 1.28 | 12.6 / 10.4 / 13.8 | 27 | 0 | punt | 0.00 |
| x102 | clear | 3 | 3 | 9:08 | 14 | own 21-yard line | your team leads by 4 points | punt | 5.25 | 65.1 / 60.2 / 70.3 | 22 | 0 | punt | 0.00 |
| x103 | close | 2 | 2 | 0:10 | 2 | opponent's 2-yard line | your team leads by 11 points | try_for_first_down | 0.14 | 93.8 / 93.7 / - | 50 | 99 | field_goal | 0.14 |
| x104 | close | 2 | 2 | 1:38 | 5 | opponent's 6-yard line | your team trails by 3 points | field_goal | 0.79 | 56.1 / 56.9 / - | 39 | 99 | field_goal | 0.00 |
| x105 | between | 3 | 3 | 14:03 | 9 | own 18-yard line | your team leads by 3 points | punt | 3.03 | 37.1 / 30.8 / 40.1 | 28 | 0 | punt | 0.00 |
| x106 | close | 2 | 3 | 8:34 | 12 | opponent's 29-yard line | your team trails by 11 points | field_goal | 0.64 | 21.0 / 21.6 / - | 21 | 76 | field_goal | 0.00 |
| x107 | between | 3 | 2 | 4:45 | 5 | 50-yard line | your team trails by 7 points | try_for_first_down | 2.57 | 31.1 / 24.9 / 28.6 | 44 | 12 | punt | 2.57 |
| x108 | clear | 3 | 2 | 4:48 | 21 | own 33-yard line | tied | punt | 5.16 | 67.9 / 64.0 / 73.0 | 7 | 0 | punt | 0.00 |
| x109 | close | 2 | 1 | 10:51 | 3 | opponent's 3-yard line | tied | try_for_first_down | 1.42 | 65.9 / 64.4 / - | 38 | 99 | try_for_first_down | 0.00 |
| x110 | between | 2 | 2 | 5:26 | 10 | opponent's 30-yard line | your team trails by 7 points | field_goal | 3.46 | 38.6 / 42.1 / - | 25 | 75 | field_goal | 0.00 |
| x111 | clear | 3 | 4 | 3:23 | 3 | opponent's 39-yard line | your team trails by 6 points | try_for_first_down | 7.08 | 32.4 / 25.3 / 18.3 | 57 | 67 | no_play | - |
| x112 | clear | 3 | 3 | 0:56 | 13 | own 41-yard line | your team leads by 4 points | punt | 6.10 | 46.3 / 40.0 / 52.4 | 17 | 0 | punt | 0.00 |
| x113 | between | 3 | 1 | 3:39 | 2 | opponent's 49-yard line | your team trails by 7 points | try_for_first_down | 3.78 | 22.2 / 17.2 / 18.5 | 62 | 20 | try_for_first_down | 0.00 |
| x114 | clear | 3 | 4 | 2:00 | 4 | opponent's 42-yard line | your team trails by 3 points | try_for_first_down | 6.67 | 34.3 / 27.6 / 22.6 | 47 | 42 | field_goal | 6.67 |
| x115 | between | 3 | 2 | 15:00 | 17 | own 41-yard line | your team trails by 7 points | punt | 2.73 | 18.2 / 15.8 / 20.9 | 11 | 0 | punt | 0.00 |
| x116 | close | 3 | 3 | 11:24 | 5 | opponent's 48-yard line | your team leads by 3 points | try_for_first_down | 0.74 | 68.4 / 62.5 / 67.7 | 44 | 19 | punt | 0.74 |
| x117 | clear | 3 | 3 | 3:09 | 30 | own 14-yard line | your team trails by 4 points | punt | 5.21 | 16.3 / 14.7 / 21.6 | 3 | 0 | punt | 0.00 |
| x118 | clear | 3 | 4 | 0:37 | 1 | own 44-yard line | tied | try_for_first_down | 10.65 | 67.5 / 30.0 / 56.9 | 73 | 0 | punt | 10.65 |
| x119 | close | 3 | 4 | 6:20 | 10 | own 27-yard line | your team trails by 4 points | punt | 1.70 | 22.5 / 14.0 / 24.2 | 26 | 0 | punt | 0.00 |
| x120 | close | 3 | 2 | 11:31 | 6 | own 31-yard line | your team leads by 8 points | punt | 1.15 | 77.3 / 71.9 / 78.5 | 41 | 0 | punt | 0.00 |
| x121 | between | 2 | 1 | 5:45 | 2 | opponent's 11-yard line | tied | try_for_first_down | 4.19 | 79.4 / 75.2 / - | 55 | 98 | field_goal | 4.19 |
| x122 | between | 3 | 1 | 3:47 | 2 | own 32-yard line | your team trails by 6 points | try_for_first_down | 2.30 | 26.9 / 18.7 / 24.6 | 54 | 0 | punt | 2.30 |
| x123 | between | 3 | 3 | 12:51 | 11 | own 44-yard line | your team leads by 11 points | punt | 4.17 | 73.5 / 69.0 / 77.7 | 23 | 0 | punt | 0.00 |
| x124 | clear | 3 | 3 | 4:49 | 11 | own 35-yard line | your team leads by 3 points | punt | 5.28 | 43.9 / 35.4 / 49.1 | 26 | 0 | punt | 0.00 |
| x125 | close | 3 | 1 | 12:54 | 1 | own 40-yard line | tied | try_for_first_down | 1.58 | 24.5 / 16.6 / 22.9 | 69 | 0 | punt | 1.58 |
| x126 | clear | 3 | 2 | 0:34 | 10 | own 28-yard line | your team leads by 3 points | punt | 5.27 | 42.7 / 36.2 / 48.0 | 27 | 0 | punt | 0.00 |
| x127 | clear | 3 | 4 | 0:27 | 16 | own 42-yard line | tied | punt | 7.69 | 23.7 / 13.5 / 31.4 | 12 | 0 | punt | 0.00 |
| x128 | close | 2 | 2 | 3:10 | 7 | opponent's 11-yard line | your team leads by 14 points | try_for_first_down | 1.34 | 86.7 / 85.3 / - | 32 | 98 | field_goal | 1.34 |
| x129 | between | 3 | 3 | 11:58 | 5 | own 18-yard line | your team leads by 10 points | punt | 2.27 | 68.6 / 60.7 / 70.9 | 42 | 0 | punt | 0.00 |
| x130 | clear | 3 | 4 | 7:10 | 2 | own 38-yard line | your team trails by 3 points | try_for_first_down | 6.93 | 34.9 / 17.6 / 28.0 | 56 | 0 | punt | 6.93 |
| x131 | between | 3 | 1 | 8:47 | 13 | own 8-yard line | tied | punt | 3.63 | 64.4 / 60.0 / 68.0 | 21 | 0 | punt | 0.00 |
| x132 | between | 2 | 2 | 2:27 | 1 | opponent's 11-yard line | your team trails by 7 points | try_for_first_down | 3.54 | 47.8 / 44.3 / - | 64 | 97 | no_play | - |
| x133 | close | 3 | 1 | 13:21 | 9 | own 30-yard line | tied | punt | 1.63 | 61.7 / 54.3 / 63.3 | 34 | 0 | try_for_first_down | 1.63 |
| x134 | clear | 3 | 4 | 2:00 | 9 | opponent's 47-yard line | your team trails by 3 points | try_for_first_down | 5.00 | 20.4 / 15.4 / 14.2 | 29 | 23 | try_for_first_down | 0.00 |
| x135 | between | 2 | 4 | 8:44 | 4 | opponent's 11-yard line | your team trails by 3 points | field_goal | 2.69 | 36.8 / 39.5 / - | 37 | 97 | field_goal | 0.00 |
| x136 | between | 2 | 3 | 6:24 | 6 | opponent's 8-yard line | your team trails by 6 points | try_for_first_down | 3.56 | 47.0 / 43.4 / - | 42 | 98 | field_goal | 3.56 |
| x137 | close | 2 | 3 | 2:38 | 12 | opponent's 12-yard line | your team leads by 11 points | field_goal | 1.12 | 91.7 / 92.8 / - | 14 | 97 | field_goal | 0.00 |
| x138 | clear | 3 | 4 | 0:57 | 6 | own 24-yard line | your team trails by 5 points | try_for_first_down | 5.55 | 6.0 / 0.0 / 0.5 | 38 | 0 | no_play | - |
| x139 | close | 3 | 2 | 3:05 | 14 | own 49-yard line | your team trails by 4 points | punt | 1.99 | 37.6 / 33.7 / 39.6 | 19 | 10 | punt | 0.00 |
| x140 | between | 2 | 1 | 4:40 | 9 | opponent's 16-yard line | your team leads by 7 points | field_goal | 2.51 | 77.1 / 79.6 / - | 22 | 93 | field_goal | 0.00 |
| x141 | clear | 3 | 4 | 14:04 | 1 | own 40-yard line | your team leads by 2 points | try_for_first_down | 6.34 | 51.6 / 33.2 / 45.2 | 68 | 0 | punt | 6.34 |
| x142 | clear | 3 | 2 | 0:03 | 2 | opponent's 39-yard line | your team leads by 4 points | field_goal | 6.33 | 42.0 / 48.3 / 41.7 | 51 | 54 | field_goal | 0.00 |
| x143 | clear | 3 | 4 | 12:47 | 27 | own 43-yard line | your team leads by 7 points | punt | 8.22 | 68.9 / 64.4 / 77.1 | 3 | 0 | punt | 0.00 |
| x144 | close | 2 | 3 | 7:20 | 7 | opponent's 29-yard line | your team trails by 10 points | try_for_first_down | 1.36 | 26.7 / 25.4 / - | 36 | 76 | field_goal | 1.36 |
| x145 | clear | 3 | 3 | 11:27 | 23 | own 19-yard line | your team leads by 4 points | punt | 7.17 | 36.4 / 33.9 / 43.6 | 5 | 0 | punt | 0.00 |
| x146 | close | 3 | 2 | 8:37 | 16 | opponent's 44-yard line | your team trails by 3 points | field_goal | 0.81 | 28.7 / 30.7 / 29.9 | 13 | 35 | punt | 0.81 |
| x147 | between | 3 | 1 | 4:19 | 7 | own 38-yard line | your team leads by 7 points | punt | 2.71 | 56.6 / 48.8 / 59.3 | 34 | 0 | punt | 0.00 |
| x148 | between | 2 | 4 | 14:18 | 6 | opponent's 10-yard line | your team leads by 4 points | field_goal | 2.00 | 83.3 / 85.3 / - | 39 | 97 | field_goal | 0.00 |
| x149 | close | 3 | 3 | 3:33 | 7 | own 44-yard line | your team leads by 4 points | punt | 1.12 | 51.8 / 41.3 / 53.0 | 38 | 0 | punt | 0.00 |
