from core.unibot import reply_movie_tv
print(reply_movie_tv("Chernobyl episode 2 summary", last_lang="en")[0])

from core.lml import load_kb
kb = load_kb()
chernobyl = next(tv for tv in kb["tv"] if "chernobyl" in tv["id"].lower())
print(chernobyl.keys())
for s in chernobyl.get("seasons", []):
    for ep in s.get("episodes", []):
        print(ep)
