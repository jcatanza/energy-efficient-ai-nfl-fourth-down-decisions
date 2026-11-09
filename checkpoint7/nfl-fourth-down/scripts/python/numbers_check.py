import re
import sys
import collections


def nums(p):
    t = open(p, encoding="utf-8").read()
    return collections.Counter(
        x.rstrip(",.") for x in re.findall(r"\$?\d[\d,]*(?:\.\d+)?%?", t)
    )


base = nums(sys.argv[1])
for p in sys.argv[2:]:
    b = nums(p)
    print(
        p,
        "| distinct numbers:",
        len(b),
        "| absent vs base:",
        sorted(k for k in base if k not in b) or "none",
    )
print("base distinct numbers:", len(base))
