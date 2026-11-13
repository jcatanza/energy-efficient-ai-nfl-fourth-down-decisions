# Argues for choice: does a model's reason support its decision?

Each reply in the trial gives an action and a short reason, of about 52 words. This folder
measures whether the reason argues for the action the model chose.

Take play c01 as an example. The model chose to try for a first down and wrote: "Since we are on
4th and 9, attempting a field goal would only give us 3 points, which isn't enough to close the
7-point gap." That reason argues for its choice. A reason that ends "so a punt is the safer
option" after choosing to try for a first down does not.

Two measures answer the question:

1. **Argues for choice.** A second model, the judge, reads each reason and names the action it
   argues for, or "unclear". A program cannot do this, because two in three reasons name more
   than one action.
2. **Cited figures.** This measure runs on the condition "Game situation plus actions' win
   probabilities". A program looks up each percentage in the reason among the win probabilities
   the prompt printed. It reports whether the cited figures favor the choice. It makes no model
   call.

## The judge

- **Model:** gpt-oss-120b, which has open weights. Anyone can download it and rerun it, and its
  weights cannot change between runs. Its family is not among the seven tested models (Llama,
  Gemma, Qwen, Mistral, Cohere).
- **Settings:** temperature 0, low reasoning effort, 1,000 output tokens at most. The script pins
  it to hosts that serve the released 4-bit (fp4) weights.
- **What it sees:** the reason and the offered actions only. It does not see the game situation,
  so it cannot answer with its own view of the best play. It does not see the chosen action, so it
  cannot simply agree.
- **The rule for a reason whose numbers contradict its conclusion:** the stated conclusion counts.
  Joseph Catanzarite ruled this on 9 November 2026. The cited-figures measure catches the
  contradiction itself.
- **Two runs:** the judge reads every reason twice (runs 1 and 2), so the report can say how often
  it agrees with itself. Results come from run 1.

## The check against hand labels

The check counts agreement on one question: does the reason argue for the model's choice, yes
or no? "Argues for another" and "unclear" both answer no. The judge's numbers count only if it
agrees with a person on at least 45 of 50 reasons, on each of two sheets. The limit of 45 is set
arbitrarily.

1. **Sheet 1** (`labels_sheet.csv`) holds 50 reasons drawn by a fixed rule: the valid replies
   whose call key has the smallest SHA-256 hash. All 50 argued for the model's choice, so this
   sheet could not test whether the judge catches a reason that does not.
2. **Sheet 2** (`labels_sheet_2.csv`) holds 29 reasons the judge said do not argue for the
   choice and 21 it said do, in shuffled order. `python judge/score_judge.py --write-sheet-2` writes it.
3. **Sheet 3** (`labels_sheet_3.csv`) checks the smaller judge, gpt-oss-20b. It holds the 9
   reasons that gpt-oss-20b alone says do not argue for the choice and 41 that both judges pass,
   in shuffled order. `python judge/weaker_judge_sheet.py --sheet` writes it, and `--score`
   writes `../results/weaker_judge_sheet_3_scores.md`. Sheets 2 and 3 together hold every reason
   where the two judges give different yes/no answers. The scores leave out Llama 3.2 1B, which
   left the study (study log entries 16 and 27); its reasons hold 43 of the 150 hand labels.

Joseph Catanzarite made the hand labels on all three sheets. `hand_labels.json` in the study folder
records who labeled every hand-labeled set, and a test fails when a labeled file is missing there.
Louis Pierre independently labeled the second copy of sheet 2 in
`labels_sheet_2_second.csv` on 13 November 2026.

On sheet 2 the judge gave the exact same label on only 36 of 50 reasons; most misses were
"argues for another" against "unclear". So the report does not split those two. Joseph Catanzarite
chose the yes/no test after he had seen the sheet 2 labels, on the principle that the headline is a
yes/no share. He states that seeing the labels did not influence the choice.

To label a sheet:

1. Build the labeling page: `python judge/make_label_page.py --out labels.html`, adding
   `--sheet judge/labels_sheet_2.csv` for sheet 2.
2. Open the page in a browser. It needs no internet connection.
3. For each reason, click the action it concludes for, or "Unclear". Keys 1 to 4 also work. Label
   by the stated conclusion, even when the reason's numbers are wrong.
4. The browser keeps the labels while you work. A private window, another browser or cleared
   browser data loses them.
5. Press "Download labels". Copy the downloaded file over the sheet it came from; it has the
   same columns, with `your_label` filled in.

The page shows only the reason and the offered actions, which is what the judge sees.

## Files

| File | What it does |
|---|---|
| `judge_reasons.py` | Writes the labeling sheet (`--sheet`) and sends the judge calls. |
| `own_numbers.py` | The cited-figures check. |
| `score_judge.py` | Writes `../results/judge_scores.md` and `../results/judged_replies.csv`. |
| `make_label_page.py` | Builds the labeling page from `labels_sheet.csv`; the facts check uses it too. |
| `labels_sheet.csv`, `labels_sheet_2.csv`, `labels_sheet_3.csv` | The three sheets of 50 reasons, with the hand labels. |
| `labels_page.html`, `labels_page_2.html`, `labels_page_3.html` | The labeling pages, built by `make_label_page.py`. |
| `../results/judge.jsonl` | One record per judge call: 6,136 calls, two runs over 3,068 reasons. |
| `weaker_judge.py` | Runs the smaller gpt-oss-20b on the 100 hand-labeled reasons and writes `../results/weaker_judge_scores.md`. |
| `../results/weaker_judge.jsonl` | One record per gpt-oss-20b call: 200 calls, two runs over the 100 reasons. |
| `weaker_judge_sheet.py` | Runs gpt-oss-20b on all 3,068 reasons, writes sheet 3 (`--sheet`) and scores it (`--score`). |
| `../results/weaker_judge_all.jsonl` | One record per gpt-oss-20b call: 3,068 calls, run 1 only. |
| `../results/weaker_judge_sheet_3_scores.md` | Both judges against the hand labels, for the models still in the study, and every reason where the judges disagree. |

## Rerunning

From `checkpoint7/nfl-fourth-down/`, with the OpenRouter key in a JSON file:

```bash
python judge/judge_reasons.py --dry-run
python judge/judge_reasons.py --key-file PATH
python judge/score_judge.py
```

The judge run needs a new output file, or `--resume` after a stop. Both runs cost about $0.13 at
the November 2026 prices. The tests are in `tests/test_nfl_judge.py`.
