import re
import urllib.request
import os
from tokenizers import Tokenizer

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = (
    os.environ["NFL_DATA"].rstrip("/") + "/"
)  # data folder: nfl4th/ holds the downloads, rtools/ the R outputs (see README)
D = DATA + "nfl4th/"
raw = open(
    os.path.join(HERE, "..", "..", "football_prompt_draft_2026-11-07.txt")
).read()
parts = dict(re.findall(r"=== (\w+) ===\n(.*?)(?=\n=== |\Z)", raw, flags=re.S))
texts = {
    c: parts["BASE"].replace("{CONDITION_BLOCK}", parts[c])
    for c in ("NONE", "COMPONENTS", "FULL")
}
sources = {
    "Qwen 2.5 7B": "Qwen/Qwen2.5-7B-Instruct",
    "Llama 3.1 8B (mirror)": "unsloth/Llama-3.1-8B-Instruct",
    "Llama 3.2 1B (mirror)": "unsloth/Llama-3.2-1B-Instruct",
    "Llama 3.2 3B (mirror)": "unsloth/Llama-3.2-3B-Instruct",
    "Gemma 3 4B (mirror)": "unsloth/gemma-3-4b-it",
    "Ministral 8B 2512": "mistralai/Ministral-3-8B-Instruct-2512",
    "Command R7B (mirror)": "mlx-community/c4ai-command-r7b-12-2024-bf16",
}
print(f"{'tokenizer':24s} {'None':>5s} {'Comp.':>5s} {'Full':>5s}")
for name, repo in sources.items():
    path = D + "tok_" + repo.replace("/", "_") + ".json"
    try:
        if not os.path.exists(path):
            urllib.request.urlretrieve(
                f"https://huggingface.co/{repo}/resolve/main/tokenizer.json", path
            )
        t = Tokenizer.from_file(path)
        n = [len(t.encode(texts[c]).ids) for c in ("NONE", "COMPONENTS", "FULL")]
        print(f"{name:24s} {n[0]:5d} {n[1]:5d} {n[2]:5d}")
    except Exception as e:
        print(f"{name:24s} ERROR {str(e)[:70]}")
