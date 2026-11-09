import re
import json
import tiktoken
from tokenizers import Tokenizer
import os

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = (
    os.environ["NFL_DATA"].rstrip("/") + "/"
)  # data folder: nfl4th/ holds the downloads, rtools/ the R outputs (see README)
S = DATA + "nfl4th/"
raw = open(
    os.path.join(HERE, "..", "..", "football_prompt_draft_2026-11-07.txt")
).read()
parts = dict(re.findall(r"=== (\w+) ===\n(.*?)(?=\n=== |\Z)", raw, flags=re.S))
qwen = Tokenizer.from_file(S + "qwen_tokenizer.json")
o200 = tiktoken.get_encoding("o200k_base")
cl100 = tiktoken.get_encoding("cl100k_base")
res = {}
for cond in ("NONE", "COMPONENTS", "FULL"):
    text = parts["BASE"].replace("{CONDITION_BLOCK}", parts[cond])
    res[cond] = {
        "words": len(text.split()),
        "qwen2.5": len(qwen.encode(text).ids),
        "o200k": len(o200.encode(text)),
        "cl100k": len(cl100.encode(text)),
    }
    print(cond, res[cond])
json.dump(res, open(S + "football_tokens.json", "w"))
