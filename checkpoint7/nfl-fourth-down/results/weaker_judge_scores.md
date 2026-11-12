# A smaller judge: gpt-oss-20b on the 100 hand-labeled reasons

Written by `judge/weaker_judge.py`; the method is in that script's opening comment.
Agreement counts the reasons, of 50 on each sheet, where the judge's run 1 and the hand label give the same answer to one question: does the reason argue for the model's choice? A judge passes a sheet with at least 45 of 50.

| Sheet | Judge | Agreement with the hand labels (yes/no) | Same exact label | Passes |
|---|---|---|---|---|
| Sheet 1 | gpt-oss-120b | 50 of 50 | 50 of 50 | yes |
| Sheet 1 | gpt-oss-20b | 50 of 50 | 50 of 50 | yes |
| Sheet 2 | gpt-oss-120b | 45 of 50 | 36 of 50 | yes |
| Sheet 2 | gpt-oss-20b | 45 of 50 | 39 of 50 | yes |

gpt-oss-20b passes on both sheets. Sheet 2 was drawn from the reasons gpt-oss-120b flagged, so it tests the smaller judge mainly where the larger one said no. A reason that only the smaller judge misreads would rarely reach either sheet.

| Check | Result |
|---|---|
| gpt-oss-20b gives the same label in runs 1 and 2 | 97 of 100 reasons |
| gpt-oss-20b and gpt-oss-120b give the same yes/no answer (run 1) | 94 of 100 reasons |
| Failed gpt-oss-20b calls | 0 of 200 |
| Tokens sent and received | 61,236 in, 14,759 out |
| Cost at the hosts' listed prices (11 November 2026) | $0.0038 |
| Hosts that answered | CoreWeave |
