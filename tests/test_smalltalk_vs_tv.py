from core.unibot import reply_chatbot

def test_not_greet_on_tv_question():
    ans, lang = reply_chatbot("What are the genres of The Haunting of Hill House?", None)
    assert "Genre" in ans and "Haunting" in ans

def test_greet_is_exact_not_substring():
    ans, lang = reply_chatbot("hi", None)
    assert "Movie/TV chatbot" in ans and lang == "en"

def test_help_not_triggered_by_partial_words():
    ans, lang = reply_chatbot("Which studio produced this?", None)
    assert "Studio" in ans or "studio" in ans  # movie/TV path
