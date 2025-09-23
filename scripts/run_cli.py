# -*- coding: utf-8 -*-
from core.detection import detect_language
from core.routing import choose_language
from core.handlers import reply_en, reply_si, reply_ta

def main():
    print("Multilingual Chatbot CLI (Sinhala • Tamil • English)")
    print("Type 'exit' to quit.")
    while True:
        try:
            text = input("You: ").strip()
        except (EOFError, KeyboardInterrupt):
            break
        if not text or text.lower() in {"exit","quit"}:
            break
        det = detect_language(text)
        lang = choose_language(det)
        if lang == "si":
            ans = reply_si(text)
        elif lang == "ta":
            ans = reply_ta(text)
        else:
            ans = reply_en(text)
        print(f"Bot ({lang}): {ans}")
    print("Bye!")

if __name__ == "__main__":
    main()
