from core.answers import compose_answer

print(compose_answer("ask_director", "inception_2010", "en"))
print(compose_answer("ask_cast", "inception_2010", "si"))
print(compose_answer("ask_summary", "inception_2010", "ta"))

print(compose_answer("ask_seasons", "breaking_bad_2008", "en"))
print(compose_answer("ask_episodes", "breaking_bad_2008", "si"))
print(compose_answer("ask_release_date", "breaking_bad_2008", "ta"))
