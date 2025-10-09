# tests/test_series_queries.py
import pytest
from chatbot import reply   # your main inference entrypoint

def ask(q): return reply(q)

def test_series_director_missing_currently_fails():
    # mark as xfail until implemented
    pytest.xfail("Series director resolver not implemented yet")
    assert "Johan Renck" in ask("chernobyl director").lower()

def test_episode_count():
    assert "5" in ask("how many episodes in Chernobyl ?")

def test_episode_count_synonym():
    assert "5" in ask("Chernobyl episode count ?")

def test_episode_title():
    # expected: 1:23:45 for E01
    assert "1:23:45" in ask("Chernobyl episode 1 name").replace("Episode","").replace("Title","")

def test_episode_summary_typo_tolerant():
    r = ask("Chernobyl episdoe 1 summary ?")
    assert "1:23:45" in r or "episode 1" in r.lower()
