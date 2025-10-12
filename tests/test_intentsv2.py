from core.intents import list_intents
from core.intents import detect_intent

print([i for i in list_intents() if "episode" in i or "created" in i])


print(detect_intent("episode 3 summary", "en"))      # -> ('ask_episode_summary', 'episode summary' or similar)
print(detect_intent("who created Chernobyl", "en"))  # -> ('ask_created_by', 'who created')
print(detect_intent("how many episodes", "en"))      # -> ('ask_episode_count', 'how many episodes')
print(detect_intent("summary", "en"))                # -> ('ask_summary', 'summary')

print(detect_intent("episode 1 summary", "en"))   # expect -> ask_episode_summary
print(detect_intent("episode 3 name", "en"))      # expect -> ask_episode_name
print(detect_intent("who directed Chernobyl", "en"))  # expect -> ask_director
print(detect_intent("who created Chernobyl", "en"))   # expect -> ask_created_by

from core.unibot import reply_movie_tv
print(reply_movie_tv("Chernobyl episode 2 summary", last_lang="en")[0])
