from core.unibot import reply_movie_tv
print(reply_movie_tv("Chernobyl episode 2 summary", last_lang="en")[0])

from core.lml import load_kb

kb = load_kb()
chernobyl = next(tv for tv in kb["tv"] if tv["id"] == "chernobyl_2019")

print("=== Seasons ===", len(chernobyl.get("seasons", [])))
for i, s in enumerate(chernobyl.get("seasons", []), 1):
    eps = s.get("episodes") or []

    # flatten any nested lists
    flat = []
    stack = list(eps)
    while stack:
        x = stack.pop(0)
        if isinstance(x, list):
            stack = x + stack
        else:
            flat.append(x)

    print(f"Season {i}: episodes={len(flat)}")
    for j, ep in enumerate(flat):
        if isinstance(ep, dict):
            print(f"  EP[{j}] keys={list(ep.keys())}")
        else:
            print(f"  EP[{j}] (non-dict) type={type(ep).__name__}")
