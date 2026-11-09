import json
import urllib.request

ids = [
    "deepseek-ai/DeepSeek-R1-0528-Qwen3-8B",
    "deepseek-ai/DeepSeek-R1-Distill-Qwen-7B",
    "tiiuae/Falcon-H1R-7B",
    "google/gemma-4-12B-it",
    "nvidia/NVIDIA-Nemotron-3-Nano-4B-BF16",
    "nvidia/NVIDIA-Nemotron-Nano-9B-v2",
    "allenai/Olmo-3-7B-Think",
    "microsoft/Phi-4-mini-reasoning",
    "Qwen/Qwen3.5-4B",
    "Qwen/Qwen3.5-9B",
]
for i in ids:
    try:
        d = json.load(
            urllib.request.urlopen(f"https://huggingface.co/api/models/{i}", timeout=30)
        )
        print(
            f"{i:42s} created {d.get('createdAt', '?')[:10]}  last modified {d.get('lastModified', '?')[:10]}"
        )
    except Exception as e:
        print(f"{i:42s} ERROR {e}")
