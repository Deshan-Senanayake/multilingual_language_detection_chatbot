from core.unibot import reply_movie_tv
from core.unibot import reply_chatbot

def main():
    print("🎬 Movie/TV Chatbot (EN • SI • TA) — type 'exit' to quit.")
    last_lang = None
    while True:
        try:
            text = input("You: ").strip()
        except (EOFError, KeyboardInterrupt):
            break
        if not text or text.lower() in {"exit", "quit"}:
            break

        #ans, last_lang = reply_movie_tv(text, last_lang=last_lang)
        ans, answer_lang = reply_chatbot(text, last_lang=last_lang)
        print(f"Bot: {ans}")

if __name__ == "__main__":
    main()
 