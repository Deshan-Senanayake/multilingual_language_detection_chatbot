from core.answers import compose_answer

print(compose_answer("ask_director", "inception_2010", "en"))
print(compose_answer("ask_cast", "inception_2010", "si"))
print(compose_answer("ask_summary", "inception_2010", "ta"))

print(compose_answer("ask_created_by", "chernobyl_2019", "en"))
print(compose_answer("ask_director", "chernobyl_2019", "en"))

# Episodes total
print(compose_answer("ask_episode_count", "chernobyl_2019", "en"))

# Episode name / summary (forcing episode via kwargs)
print(compose_answer("ask_episode_name", "chernobyl_2019", "en", episode=1))
print(compose_answer("ask_episode_summary", "chernobyl_2019", "en", episode=1))


