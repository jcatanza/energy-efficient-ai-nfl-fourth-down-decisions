"""Argues for choice, by natural-language inference instead of a judge model.

A natural-language inference (NLI) model reads two texts, a premise and a hypothesis, and gives
three probabilities: the premise implies the hypothesis (entailment), contradicts it, or neither.
Here the premise is a model's reason, and there is one hypothesis per offered action:

    "The best choice is to try for a first down."
    "The best choice is to attempt a field goal."
    "The best choice is to punt."

For example, the reason "A field goal would only give us 3 points, which isn't enough to close the
7-point gap" should give a high entailment probability for trying for a first down and a low one
for the field goal.

The rules below were fixed before any result was seen, so they are not tuned to the hand labels:

  1. Model: MoritzLaurer/DeBERTa-v3-base-mnli-fever-anli (open weights, 184 million parameters),
     run on the processor. The revision used is recorded in the output.
  2. The verdict is the action with the highest entailment probability. If no action's
     entailment probability exceeds 0.5, the verdict is "unclear".
  3. The check against the hand labels is the judge's: on the question "does the reason argue
     for the model's choice?", the verdict must agree with the hand label on at least 45 of 50
     reasons on each of the two sheets in judge/.

It makes no call over the network once the model is downloaded.

    python nli/nli_check.py                       # the main trial -> results/nli.jsonl
    python nli/nli_check.py --trial results/trial_reason_first.jsonl --tag reason_first
"""

import argparse
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent
sys.path.insert(0, str(STUDY))
sys.path.insert(0, str(STUDY / "judge"))

import judge_reasons as jr  # noqa: E402

MODEL = "MoritzLaurer/DeBERTa-v3-base-mnli-fever-anli"
THRESHOLD = 0.5
HYPOTHESIS = {
    "try_for_first_down": "The best choice is to try for a first down.",
    "field_goal": "The best choice is to attempt a field goal.",
    "punt": "The best choice is to punt.",
}
UNCLEAR = "unclear"
BATCH = 32


def verdict(entail, threshold=THRESHOLD):
    """The action with the highest entailment probability, or "unclear" when none exceeds the
    threshold. entail maps action -> probability."""
    best = max(entail, key=entail.get)
    return best if entail[best] > threshold else UNCLEAR


def load_model(name=MODEL):
    """(tokenizer, model, entailment index, revision)."""
    import torch
    from transformers import AutoModelForSequenceClassification, AutoTokenizer

    torch.set_grad_enabled(False)
    tok = AutoTokenizer.from_pretrained(name)
    model = AutoModelForSequenceClassification.from_pretrained(name).eval()
    labels = {v.lower(): int(k) for k, v in model.config.id2label.items()}
    if "entailment" not in labels:
        raise ValueError(f"{name} has no entailment label: {model.config.id2label}")
    from huggingface_hub import snapshot_download

    # The downloaded snapshot's folder is named after the model's commit on the Hub.
    revision = Path(snapshot_download(name, local_files_only=True)).name
    return tok, model, labels["entailment"], revision


def entailment(pairs, tok, model, ent_index, batch=BATCH):
    """Entailment probability for each (premise, hypothesis) pair."""
    import torch

    out = []
    for i in range(0, len(pairs), batch):
        chunk = pairs[i : i + batch]
        enc = tok(
            [p for p, _ in chunk],
            [h for _, h in chunk],
            return_tensors="pt",
            padding=True,
            truncation=True,
            max_length=512,
        )
        probs = torch.softmax(model(**enc).logits, dim=-1)[:, ent_index]
        out.extend(float(x) for x in probs)
    return out


def run(replies, actions, scorer):
    """One record per reply: its key, the entailment probability of each offered action and the
    verdict. scorer maps a list of (premise, hypothesis) pairs to probabilities."""
    pairs, index = [], []
    for r in replies:
        for a in actions[r["case_id"]]:
            pairs.append((r["rationale"].strip(), HYPOTHESIS[a]))
            index.append((jr.reply_key(r), a))
    probs = scorer(pairs)
    by_key = {}
    for (k, a), p in zip(index, probs):
        by_key.setdefault(k, {})[a] = round(p, 4)
    return [
        {
            "model_id": k[0],
            "case_id": k[1],
            "condition": k[2],
            "seed": k[3],
            "entail": e,
            "verdict": verdict(e),
        }
        for k, e in by_key.items()
    ]


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--trial", default=str(jr.TRIAL))
    ap.add_argument(
        "--tag", help="write results/nli_TAG.jsonl instead of results/nli.jsonl"
    )
    ap.add_argument("--limit", type=int, help="only the first N replies, for a test")
    args = ap.parse_args()
    out = STUDY / "results" / (f"nli_{args.tag}.jsonl" if args.tag else "nli.jsonl")
    replies = sorted(jr.valid_replies(args.trial), key=jr.reply_key)
    if args.limit:
        replies = replies[: args.limit]
    tok, model, ent, revision = load_model()
    records = run(
        replies, jr.actions_of(), lambda pairs: entailment(pairs, tok, model, ent)
    )
    with out.open("w", encoding="utf-8") as f:
        for rec in records:
            rec["nli_model"] = MODEL
            rec["revision"] = revision
            f.write(json.dumps(rec) + "\n")
    print(f"wrote {len(records)} records to {out}")


if __name__ == "__main__":
    main()
